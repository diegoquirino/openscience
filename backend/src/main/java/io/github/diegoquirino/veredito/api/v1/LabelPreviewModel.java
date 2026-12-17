package io.github.diegoquirino.veredito.api.v1;

import io.github.diegoquirino.veredito.dashboard.DashboardService.LabelPreviewSystem;
import io.swagger.v3.oas.annotations.media.Schema;
import java.time.Instant;
import java.util.List;
import org.springframework.hateoas.RepresentationModel;

@Schema(
        name = "LabelPreview",
        description = "Per-system lean preview of rater 1 and rater 2 final classifications (spec 056); no PII.")
public class LabelPreviewModel extends RepresentationModel<LabelPreviewModel> {

    private final Instant generatedAt;
    private final List<LabelPreviewSystem> systems;

    public LabelPreviewModel(Instant generatedAt, List<LabelPreviewSystem> systems) {
        this.generatedAt = generatedAt;
        this.systems = systems == null ? List.of() : List.copyOf(systems);
    }

    public Instant getGeneratedAt() {
        return generatedAt;
    }

    public List<LabelPreviewSystem> getSystems() {
        return systems;
    }
}
