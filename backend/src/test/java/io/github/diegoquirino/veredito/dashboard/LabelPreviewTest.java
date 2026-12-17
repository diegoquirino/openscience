package io.github.diegoquirino.veredito.dashboard;

import static org.assertj.core.api.Assertions.assertThat;

import io.github.diegoquirino.veredito.dashboard.DashboardQuery.LabelPreviewFact;
import io.github.diegoquirino.veredito.dashboard.DashboardService.LabelChoice;
import io.github.diegoquirino.veredito.dashboard.DashboardService.LabelPreviewSystem;
import java.util.List;
import org.junit.jupiter.api.Test;

/** Spec 053: grouping and agree flag for the dashboard label preview. */
class LabelPreviewTest {

    @Test
    void groupsBySystemInFirstSeenOrderAndComputesAgree() {
        List<LabelPreviewSystem> preview = DashboardService.labelPreview(List.of(
                fact("minitest", "a", "LOW", "KEEP", "LOW", "KEEP"),
                fact("itrust", "b", "HIGH", "UPDATE", null, null),
                fact("minitest", "c", "LOW", "KEEP", "HIGH", "REMOVE")));

        assertThat(preview).extracting(LabelPreviewSystem::system).containsExactly("minitest", "itrust");
        assertThat(preview.get(0).rows()).hasSize(2);
        assertThat(preview.get(0).rows().get(0).agree()).isTrue();
        assertThat(preview.get(0).rows().get(1).agree()).isFalse();
        assertThat(preview.get(1).rows().get(0).agree()).isNull();
        assertThat(preview.get(1).rows().get(0).rater2()).isNull();
    }

    @Test
    void agreeNeedsBothSides() {
        assertThat(DashboardService.agree(null, new LabelChoice("LOW", "KEEP"))).isNull();
        assertThat(DashboardService.agree(new LabelChoice("LOW", "KEEP"), null)).isNull();
        assertThat(DashboardService.agree(new LabelChoice("LOW", "KEEP"), new LabelChoice("LOW", "KEEP")))
                .isTrue();
        assertThat(DashboardService.agree(new LabelChoice("LOW", "KEEP"), new LabelChoice("LOW", "UPDATE")))
                .isFalse();
    }

    private static LabelPreviewFact fact(
            String system,
            String key,
            String r1Impact,
            String r1Op,
            String r2Impact,
            String r2Op) {
        return new LabelPreviewFact(system, key, "UC", "MOD", "step", r1Impact, r1Op, r2Impact, r2Op);
    }
}
