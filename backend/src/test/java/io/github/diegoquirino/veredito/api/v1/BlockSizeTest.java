package io.github.diegoquirino.veredito.api.v1;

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
}
