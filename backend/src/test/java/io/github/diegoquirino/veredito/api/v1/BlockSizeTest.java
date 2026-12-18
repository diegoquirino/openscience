package io.github.diegoquirino.veredito.api.v1;

import static org.assertj.core.api.Assertions.assertThat;
import static org.hamcrest.Matchers.equalTo;
import static org.hamcrest.Matchers.hasKey;
import static org.hamcrest.Matchers.not;

import io.github.diegoquirino.veredito.support.ApiTestBase;
import org.junit.jupiter.api.AfterEach;
import org.junit.jupiter.api.BeforeEach;
import org.junit.jupiter.api.Test;

class BlockSizeTest extends ApiTestBase {

    private String admin;
    private int original;

    @BeforeEach
    void signIn() {
        admin = administratorSession();
        original = jdbc.sql("SELECT block_size FROM config WHERE id = 1").query(Integer.class).single();
    }

    @AfterEach
    void restore() {
        jdbc.sql("UPDATE config SET block_size = ? WHERE id = 1").param(original).update();
    }

    @Test
    void administratorCanRoundTripAllowedBlockSize() {
        String href = href(as(admin).get("/api/v1"), "block-size");
        as(admin).get(href)
                .then().statusCode(200)
                .body("blockSize", equalTo(original))
                .body("allowed", equalTo(java.util.List.of(5, 10, 15, 20, 25, 30)));

        as(admin).contentType("application/json")
                .body("{\"blockSize\":15}")
                .put(href)
                .then().statusCode(200)
                .body("blockSize", equalTo(15));

        as(admin).get(href).then().statusCode(200).body("blockSize", equalTo(15));
    }

    @Test
    void rejectsValueOutsideAllowedSet() {
        String href = href(as(admin).get("/api/v1"), "block-size");
        as(admin).contentType("application/json")
                .body("{\"blockSize\":12}")
                .put(href)
                .then().statusCode(400);
        as(admin).get(href).then().body("blockSize", equalTo(original));
    }

    @Test
    void visitorAndParticipantDoNotSeeBlockSize() {
        entryPoint().then().body("_links", not(hasKey("vd:block-size")));
        as(participantSession()).get("/api/v1").then().body("_links", not(hasKey("vd:block-size")));
    }

    @Test
    void recalculateMovesUnlabeledItemsIntoNewBlockSize() {
        clearStudyDatabase();
        importMinitestBatch();
        long blockId = jdbc.sql("SELECT id FROM block ORDER BY number LIMIT 1").query(Long.class).single();
        long taskId = jdbc.sql("SELECT id FROM task WHERE block_id = ? AND role = 1")
                .param(blockId)
                .query(Long.class)
                .single();
        long labeledItem = jdbc.sql("SELECT id FROM item WHERE block_id = ? ORDER BY position LIMIT 1")
                .param(blockId)
                .query(Long.class)
                .single();
        long participantId = participantIdOf(participantSession());
        jdbc.sql("""
                        INSERT INTO response (task_id, item_id, participant_id, state, change_impact,
                            maintenance_operation, comment, language, saved_at)
                        VALUES (?, ?, ?, 'draft', 'LOW', 'KEEP', null, 'pt-BR', UTC_TIMESTAMP(6))""")
                .params(taskId, labeledItem, participantId)
                .update();

        int itemsBefore = jdbc.sql("SELECT COUNT(*) FROM item").query(Integer.class).single();
        int unlabeledBefore = jdbc.sql("""
                        SELECT COUNT(*) FROM item i
                        WHERE NOT EXISTS (SELECT 1 FROM response r WHERE r.item_id = i.id)""")
                .query(Integer.class)
                .single();

        String href = href(as(admin).get("/api/v1"), "block-size");
        as(admin).contentType("application/json")
                .body("{\"blockSize\":5,\"recalculateUnlabeled\":true}")
                .put(href)
                .then().statusCode(200)
                .body("blockSize", equalTo(5))
                .body("recalculatedItemCount", equalTo(unlabeledBefore));

        assertThat(jdbc.sql("SELECT COUNT(*) FROM item").query(Integer.class).single()).isEqualTo(itemsBefore);
        assertThat(jdbc.sql("SELECT block_id FROM item WHERE id = ?")
                        .param(labeledItem)
                        .query(Long.class)
                        .single())
                .isEqualTo(blockId);
        assertThat(jdbc.sql("SELECT size FROM block WHERE id = ?")
                        .param(blockId)
                        .query(Integer.class)
                        .single())
                .isEqualTo(1);
        assertThat(jdbc.sql("SELECT MAX(size) FROM block").query(Integer.class).single()).isLessThanOrEqualTo(5);
        assertThat(jdbc.sql("""
                        SELECT COUNT(*) FROM item i
                        WHERE NOT EXISTS (SELECT 1 FROM response r WHERE r.item_id = i.id)
                          AND EXISTS (
                            SELECT 1 FROM block b WHERE b.id = i.block_id AND b.size > 5)""")
                .query(Integer.class)
                .single())
                .isZero();
    }
}
