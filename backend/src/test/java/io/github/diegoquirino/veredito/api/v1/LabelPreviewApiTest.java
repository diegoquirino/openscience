package io.github.diegoquirino.veredito.api.v1;

import static org.hamcrest.Matchers.hasKey;
import static org.hamcrest.Matchers.not;

import io.github.diegoquirino.veredito.support.ApiTestBase;
import org.junit.jupiter.api.Test;

/** Spec 056 access: label-preview is administrator-only. */
class LabelPreviewApiTest extends ApiTestBase {

    @Test
    void visitorAndParticipantDoNotSeeLabelPreview() {
        entryPoint().then().body("_links", not(hasKey("vd:label-preview")));
        as(participantSession()).get("/api/v1").then().body("_links", not(hasKey("vd:label-preview")));
    }
}
