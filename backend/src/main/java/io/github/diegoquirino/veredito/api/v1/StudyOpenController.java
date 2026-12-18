package io.github.diegoquirino.veredito.api.v1;

import static io.github.diegoquirino.veredito.api.ApiDocs.HAL_FORMS;
import static io.github.diegoquirino.veredito.api.ApiDocs.PROBLEM_JSON;

import io.github.diegoquirino.veredito.api.ProblemDetailsSchema;
import io.github.diegoquirino.veredito.api.ProblemException;
import io.github.diegoquirino.veredito.api.ProblemType;
import io.github.diegoquirino.veredito.config.StudyOpenService;
import io.swagger.v3.oas.annotations.Operation;
import io.swagger.v3.oas.annotations.media.Content;
import io.swagger.v3.oas.annotations.media.ExampleObject;
import io.swagger.v3.oas.annotations.media.Schema;
import io.swagger.v3.oas.annotations.responses.ApiResponse;
import io.swagger.v3.oas.annotations.tags.Tag;
import org.springframework.hateoas.Link;
import org.springframework.hateoas.mediatype.Affordances;
import org.springframework.http.HttpMethod;
import org.springframework.http.MediaType;
import org.springframework.web.bind.annotation.GetMapping;
import org.springframework.web.bind.annotation.PutMapping;
import org.springframework.web.bind.annotation.RequestBody;
import org.springframework.web.bind.annotation.RequestMapping;
import org.springframework.web.bind.annotation.RestController;

/** Administrator study-open toggle (spec 058). */
@RestController
@RequestMapping("/api/v1/administrator")
@Tag(name = "Administration")
public class StudyOpenController {

    static final String STUDY_OPEN = "/api/v1/administrator/study-open";

    private final StudyOpenService studyOpen;

    public StudyOpenController(StudyOpenService studyOpen) {
        this.studyOpen = studyOpen;
    }

    @GetMapping(path = "/study-open", version = "v1")
    @Operation(summary = "Read whether the study is open for TCLE and labeling")
    @ApiResponse(
            responseCode = "200",
            content = @Content(
                    mediaType = HAL_FORMS,
                    schema = @Schema(implementation = StudyOpenModel.class),
                    examples = @ExampleObject(value = """
                            {
                              "studyOpen": false,
                              "_links": {
                                "self": { "href": "/api/v1/administrator/study-open" }
                              }
                            }""")))
    @ApiResponse(
            responseCode = "401",
            content = @Content(mediaType = PROBLEM_JSON, schema = @Schema(implementation = ProblemDetailsSchema.class)))
    @ApiResponse(
            responseCode = "403",
            content = @Content(mediaType = PROBLEM_JSON, schema = @Schema(implementation = ProblemDetailsSchema.class)))
    public StudyOpenModel get() {
        return model(studyOpen.current());
    }

    @PutMapping(path = "/study-open", version = "v1", consumes = MediaType.APPLICATION_JSON_VALUE)
    @Operation(summary = "Open or close the study for TCLE and labeling (profile stays allowed when closed)")
    @ApiResponse(
            responseCode = "200",
            content = @Content(
                    mediaType = HAL_FORMS,
                    schema = @Schema(implementation = StudyOpenModel.class)))
    @ApiResponse(
            responseCode = "400",
            content = @Content(mediaType = PROBLEM_JSON, schema = @Schema(implementation = ProblemDetailsSchema.class)))
    @ApiResponse(
            responseCode = "401",
            content = @Content(mediaType = PROBLEM_JSON, schema = @Schema(implementation = ProblemDetailsSchema.class)))
    @ApiResponse(
            responseCode = "403",
            content = @Content(mediaType = PROBLEM_JSON, schema = @Schema(implementation = ProblemDetailsSchema.class)))
    public StudyOpenModel put(@RequestBody StudyOpenRequest body) {
        if (body == null || body.studyOpen() == null) {
            throw new ProblemException(ProblemType.INVALID_REQUEST);
        }
        return model(studyOpen.save(body.studyOpen()));
    }

    private StudyOpenModel model(boolean open) {
        StudyOpenModel model = new StudyOpenModel(open);
        model.add(Affordances.of(Link.of(STUDY_OPEN))
                .afford(HttpMethod.PUT)
                .withInput(StudyOpenRequest.class)
                .withInputMediaType(MediaType.APPLICATION_JSON)
                .toLink());
        return model;
    }
}
