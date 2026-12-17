package io.github.diegoquirino.veredito.api.v1;

import static org.assertj.core.api.Assertions.assertThat;
import static org.hamcrest.Matchers.contains;
import static org.hamcrest.Matchers.equalTo;
import static org.hamcrest.Matchers.hasKey;
import static org.hamcrest.Matchers.nullValue;
import static org.hamcrest.Matchers.startsWith;

import io.github.diegoquirino.veredito.support.ApiTestBase;
import io.restassured.response.Response;
import java.io.IOException;
import java.io.InputStream;
import java.sql.Timestamp;
import java.time.Instant;
import java.util.List;
import java.util.Map;
import org.junit.jupiter.api.BeforeEach;
import org.junit.jupiter.api.Test;
import org.springframework.core.io.ClassPathResource;

/** US2 of spec 005: confirm preview into blocks and free tasks. */
class ImportBatchTest extends ApiTestBase {

    @BeforeEach
    void clearStudyData() {
        clearStudyDatabase();
    }

    @Test
    void confirmMinitestStoresBlocksAndQueuePositions() throws IOException {
        String token = administratorSession();
        long itemsBefore = count("item");
        Response preview = upload(token, "minitest/veredito_minitest_vazio.csv");
        preview.then().statusCode(201);
        int previewId = preview.path("id");

        Response confirmed = as(token)
                .contentType("application/json")
                .body(Map.of("previewId", previewId))
                .post(href(preview, "confirm"));
        confirmed.then().statusCode(201)
                .header("Location", startsWith("/api/v1/batches/"))
                .body("includedCount", equalTo(38))
                .body("blockCount", equalTo(4))
                .body("blockSizes", contains(10, 10, 10, 8))
                .body("queuePositions.from", equalTo(1))
                .body("queuePositions.to", equalTo(8))
                .body("systems", contains("minitest"));

        assertThat(count("item")).isEqualTo(itemsBefore + 38);
        assertThat(count("block")).isEqualTo(4);
        assertThat(count("task")).isEqualTo(8);

        String self = confirmed.path("_links.self.href");
        as(token).get(self)
                .then().statusCode(200)
                .body("includedCount", equalTo(38))
                .body("blockSizes", contains(10, 10, 10, 8));

        List<Map<String, Object>> stored = jdbc.sql("""
                        SELECT `system`, edit_key, uc, kind, field FROM item ORDER BY id""")
                .query()
                .listOfRows();
        assertThat(stored).hasSize(38);
        assertThat(stored.getFirst().get("system")).isEqualTo("minitest");
    }

    @Test
    void listIsNewestFirst() throws IOException {
        String token = administratorSession();
        confirmFixture(token);
        // second batch from a one-row CSV built in-memory
        String header = String.join(",",
                "system", "edit_key", "uc", "kind", "field", "origin", "target",
                "origin_version", "target_version", "origin_usecase", "target_usecase", "origin_tests", "target_tests");
        String row = "minitest,extra-key,UC-X,MOD,field,o,t,1,2,ou,tu,ot,tt";
        Response preview = as(token)
                .multiPart("file", "extra.csv", (header + "\n" + row + "\n").getBytes(java.nio.charset.StandardCharsets.UTF_8), "text/csv")
                .post(EntryPointController.REQUEST_PREVIEW);
        preview.then().statusCode(201);
        as(token)
                .contentType("application/json")
                .body(Map.of("previewId", preview.<Integer>path("id")))
                .post(EntryPointController.BATCHES)
                .then().statusCode(201);

        as(token).get(EntryPointController.BATCHES)
                .then().statusCode(200)
                .body("_embedded.'vd:batches'.size()", equalTo(2))
                .body("_embedded.'vd:batches'[0].fileName", equalTo("extra.csv"))
                .body("_embedded.'vd:batches'[1].fileName", equalTo("veredito_minitest_vazio.csv"));
    }

    @Test
    void deleteBatchRemovesItemsTasksAndClassificationsLeavingOtherBatch() throws IOException {
        String token = administratorSession();
        confirmFixture(token);
        long batchA = jdbc.sql("SELECT id FROM import_batch ORDER BY id").query(Long.class).list().getFirst();
        long blockA = jdbc.sql("SELECT id FROM block WHERE batch_id = ? ORDER BY id LIMIT 1")
                .param(batchA)
                .query(Long.class)
                .single();
        long taskA = jdbc.sql("SELECT id FROM task WHERE block_id = ? AND role = 1")
                .param(blockA)
                .query(Long.class)
                .single();
        long itemA = jdbc.sql("SELECT id FROM item WHERE block_id = ? ORDER BY position LIMIT 1")
                .param(blockA)
                .query(Long.class)
                .single();
        long participantId = participantIdOf(participantSession());
        jdbc.sql("""
                        INSERT INTO response (task_id, item_id, participant_id, state, change_impact,
                            maintenance_operation, comment, language, saved_at)
                        VALUES (?, ?, ?, 'final', 'LOW', 'KEEP', 'keep-me-gone', 'pt-BR', ?)""")
                .params(taskA, itemA, participantId, Timestamp.from(Instant.now()))
                .update();

        String header = String.join(",",
                "system", "edit_key", "uc", "kind", "field", "origin", "target",
                "origin_version", "target_version", "origin_usecase", "target_usecase", "origin_tests", "target_tests");
        String row = "minitest,keep-batch-key,UC-K,MOD,field,o,t,1,2,ou,tu,ot,tt";
        Response previewB = as(token)
                .multiPart("file", "keep.csv", (header + "\n" + row + "\n").getBytes(java.nio.charset.StandardCharsets.UTF_8), "text/csv")
                .post(EntryPointController.REQUEST_PREVIEW);
        previewB.then().statusCode(201);
        Response batchB = as(token)
                .contentType("application/json")
                .body(Map.of("previewId", previewB.<Integer>path("id")))
                .post(EntryPointController.BATCHES);
        batchB.then().statusCode(201);
        long batchBId = ((Number) batchB.path("id")).longValue();

        as(token).delete("/api/v1/batches/" + batchA).then().statusCode(204);
        as(token).get("/api/v1/batches/" + batchA).then().statusCode(404);

        assertThat(count("import_batch")).isEqualTo(1);
        assertThat(jdbc.sql("SELECT COUNT(*) FROM item WHERE batch_id = ?").param(batchA).query(Long.class).single())
                .isZero();
        assertThat(jdbc.sql("SELECT COUNT(*) FROM task WHERE block_id IN (SELECT id FROM block WHERE batch_id = ?)")
                        .param(batchA)
                        .query(Long.class)
                        .single())
                .isZero();
        assertThat(jdbc.sql("SELECT COUNT(*) FROM response WHERE comment = 'keep-me-gone'")
                        .query(Long.class)
                        .single())
                .isZero();
        assertThat(jdbc.sql("SELECT COUNT(*) FROM item WHERE batch_id = ?").param(batchBId).query(Long.class).single())
                .isEqualTo(1);
        assertThat(count("participant")).isGreaterThanOrEqualTo(1);

        as(token).get("/api/v1/batches/" + batchBId).then().statusCode(200).body("fileName", equalTo("keep.csv"));
    }

    @Test
    void deleteUnknownBatchIs404() {
        String token = administratorSession();
        as(token).delete("/api/v1/batches/999999").then().statusCode(404);
    }

    @Test
    void visitorAndParticipantCannotDeleteBatch() throws IOException {
        String admin = administratorSession();
        confirmFixture(admin);
        long batchId = jdbc.sql("SELECT id FROM import_batch ORDER BY id LIMIT 1").query(Long.class).single();
        as("").delete("/api/v1/batches/" + batchId).then().statusCode(401);
        as(participantSession()).delete("/api/v1/batches/" + batchId).then().statusCode(403);
        as(admin).get("/api/v1/batches/" + batchId).then().statusCode(200).body("_links", hasKey("self"));
    }

    @Test
    void secondConfirmIgnoresEverything() throws IOException {
        String token = administratorSession();
        Response firstPreview = upload(token, "minitest/veredito_minitest_vazio.csv");
        firstPreview.then().statusCode(201);
        as(token)
                .contentType("application/json")
                .body(Map.of("previewId", firstPreview.<Integer>path("id")))
                .post(href(firstPreview, "confirm"))
                .then().statusCode(201);

        Response secondPreview = upload(token, "minitest/veredito_minitest_vazio.csv");
        secondPreview.then().statusCode(201).body("includedCount", equalTo(0));
        as(token)
                .contentType("application/json")
                .body(Map.of("previewId", secondPreview.<Integer>path("id")))
                .post(EntryPointController.BATCHES)
                .then().statusCode(200)
                .body("includedCount", equalTo(0))
                .body("id", nullValue());
    }

    private void confirmFixture(String token) throws IOException {
        Response preview = upload(token, "minitest/veredito_minitest_vazio.csv");
        preview.then().statusCode(201);
        as(token)
                .contentType("application/json")
                .body(Map.of("previewId", preview.<Integer>path("id")))
                .post(EntryPointController.BATCHES)
                .then().statusCode(201);
    }

    private Response upload(String token, String classpath) throws IOException {
        try (InputStream in = new ClassPathResource(classpath).getInputStream()) {
            byte[] bytes = in.readAllBytes();
            String name = classpath.substring(classpath.lastIndexOf('/') + 1);
            return as(token).multiPart("file", name, bytes, "text/csv")
                    .post(href(as(token).get("/api/v1"), "request-preview"));
        }
    }

    private long count(String table) {
        return jdbc.sql("SELECT COUNT(*) FROM " + table).query(Long.class).single();
    }
}
