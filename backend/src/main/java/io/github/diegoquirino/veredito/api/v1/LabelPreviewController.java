package io.github.diegoquirino.veredito.api.v1;

import static io.github.diegoquirino.veredito.api.ApiDocs.HAL_FORMS;
import static io.github.diegoquirino.veredito.api.ApiDocs.PROBLEM_JSON;

import io.github.diegoquirino.veredito.api.ProblemDetailsSchema;
import io.github.diegoquirino.veredito.dashboard.DashboardService;
import io.swagger.v3.oas.annotations.Operation;
import io.swagger.v3.oas.annotations.media.Content;
import io.swagger.v3.oas.annotations.media.Schema;
import io.swagger.v3.oas.annotations.responses.ApiResponse;
import io.swagger.v3.oas.annotations.tags.Tag;
import org.springframework.hateoas.Link;
import org.springframework.web.bind.annotation.GetMapping;
import org.springframework.web.bind.annotation.RequestMapping;
import org.springframework.web.bind.annotation.RestController;

/** Administrator label preview screen (spec 056); moved off the dashboard. */
@RestController
@RequestMapping("/api/v1/administrator")
@Tag(name = "Administration")
public class LabelPreviewController {

    static final String LABEL_PREVIEW = "/api/v1/administrator/label-preview";

    private final DashboardService dashboard;

    public LabelPreviewController(DashboardService dashboard) {
        this.dashboard = dashboard;
    }

    @GetMapping(path = "/label-preview", version = "v1")
    @Operation(summary = "Per-system Av1/Av2 classification preview (lean export columns; no PII)")
    @ApiResponse(
            responseCode = "200",
            content = @Content(
                    mediaType = HAL_FORMS,
                    schema = @Schema(implementation = LabelPreviewModel.class)))
    @ApiResponse(
            responseCode = "401",
            content = @Content(mediaType = PROBLEM_JSON, schema = @Schema(implementation = ProblemDetailsSchema.class)))
    @ApiResponse(
            responseCode = "403",
            content = @Content(mediaType = PROBLEM_JSON, schema = @Schema(implementation = ProblemDetailsSchema.class)))
    public LabelPreviewModel get() {
        DashboardService.LabelPreviewView view = dashboard.labelPreviewView();
        LabelPreviewModel model = new LabelPreviewModel(view.generatedAt(), view.systems());
        model.add(Link.of(LABEL_PREVIEW));
        return model;
    }
}
