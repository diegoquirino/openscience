package io.github.diegoquirino.veredito.api.v1;

import static org.hamcrest.Matchers.equalTo;
import static org.hamcrest.Matchers.hasItem;
import static org.hamcrest.Matchers.hasKey;
import static org.hamcrest.Matchers.not;

import io.github.diegoquirino.veredito.support.ApiTestBase;
import java.util.List;
import java.util.Map;
import org.junit.jupiter.api.Test;

/** Spec 051: administrator system evaluation order. */
class SystemOrderTest extends ApiTestBase {

    @Test
    void administratorCanRoundTripSystemOrder() {
        String admin = administratorSession();
        String href = href(as(admin).get("/api/v1"), "system-order");

        ensureSystem("sys-a-051");
        ensureSystem("sys-b-051");

        as(admin).get(href)
                .then().statusCode(200)
                .body("systems", hasItem("sys-a-051"))
                .body("systems", hasItem("sys-b-051"));

        as(admin).contentType("application/json")
                .body(Map.of("systems", List.of("sys-b-051", "sys-a-051")))
                .put(href)
                .then().statusCode(200)
                .body("systems[0]", equalTo("sys-b-051"))
                .body("systems[1]", equalTo("sys-a-051"));

        as(admin).get(href)
                .then().statusCode(200)
                .body("systems[0]", equalTo("sys-b-051"))
                .body("systems[1]", equalTo("sys-a-051"));

        as(admin).contentType("application/json")
                .body(Map.of("systems", List.of("unknown-system")))
                .put(href)
                .then().statusCode(400);

        as(admin).contentType("application/json")
                .body(Map.of("systems", List.of("sys-a-051", "sys-a-051")))
                .put(href)
                .then().statusCode(400);
    }

    @Test
    void visitorAndParticipantDoNotSeeSystemOrder() {
        entryPoint().then().body("_links", not(hasKey("vd:system-order")));
        as(participantSession()).get("/api/v1").then().body("_links", not(hasKey("vd:system-order")));
    }

    private void ensureSystem(String system) {
        Boolean exists = jdbc.sql("SELECT COUNT(*) > 0 FROM item WHERE `system` = ?")
                .param(system)
                .query(Boolean.class)
                .single();
        if (Boolean.TRUE.equals(exists)) {
            return;
        }
        jdbc.sql("""
                        INSERT INTO import_batch (file_name, imported_at, included_count, ignored_count, error_count)
                        VALUES (?, UTC_TIMESTAMP(6), 1, 0, 0)""")
                .param("seed-" + system + ".csv")
                .update();
        long batchId = jdbc.sql("SELECT id FROM import_batch ORDER BY id DESC LIMIT 1")
                .query(Long.class)
                .single();
        int number = jdbc.sql("SELECT COALESCE(MAX(number), 0) + 1 FROM block")
                .query(Integer.class)
                .single();
        jdbc.sql("INSERT INTO block (batch_id, number, size) VALUES (?, ?, 1)")
                .params(batchId, number)
                .update();
        long blockId = jdbc.sql("SELECT id FROM block WHERE batch_id = ? AND number = ?")
                .params(batchId, number)
                .query(Long.class)
                .single();
        jdbc.sql("""
                        INSERT INTO item (
                            `system`, edit_key, uc, kind, field, origin, target,
                            origin_version, target_version, origin_usecase, target_usecase,
                            origin_tests, target_tests, batch_id, block_id, position)
                        VALUES (?, ?, 'UC', 'MOD', 'flow', 'o', 't',
                                '1', '2', 'ou', 'tu', 'ot', 'tt', ?, ?, 1)""")
                .params(system, "key-" + system, batchId, blockId)
                .update();
    }
}
