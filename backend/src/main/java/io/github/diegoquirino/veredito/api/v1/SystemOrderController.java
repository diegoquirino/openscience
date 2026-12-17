package io.github.diegoquirino.veredito.api.v1;

import static io.github.diegoquirino.veredito.api.ApiDocs.HAL_FORMS;
import static io.github.diegoquirino.veredito.api.ApiDocs.PROBLEM_JSON;

import io.github.diegoquirino.veredito.api.ProblemDetailsSchema;
import io.github.diegoquirino.veredito.queue.SystemEvalOrderService;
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

/** Administrator system evaluation order (spec 051). */
@RestController
@RequestMapping("/api/v1/administrator")
@Tag(name = "Administration")
public class SystemOrderController {

    static final String SYSTEM_ORDER = "/api/v1/administrator/system-order";

    private final SystemEvalOrderService order;

    public SystemOrderController(SystemEvalOrderService order) {
        this.order = order;
    }

    @GetMapping(path = "/system-order", version = "v1")
    @Operation(summary = "Read the ordered list of systems for next-task priority")
    @ApiResponse(
            responseCode = "200",
            content = @Content(
                    mediaType = HAL_FORMS,
                    schema = @Schema(implementation = SystemOrderModel.class),
                    examples = @ExampleObject(value = """
                            {
                              "systems": ["minitest", "itrust"],
                              "_links": {
                                "self": { "href": "/api/v1/administrator/system-order" }
                              }
                            }""")))
    @ApiResponse(
            responseCode = "401",
            content = @Content(mediaType = PROBLEM_JSON, schema = @Schema(implementation = ProblemDetailsSchema.class)))
    @ApiResponse(
            responseCode = "403",
            content = @Content(mediaType = PROBLEM_JSON, schema = @Schema(implementation = ProblemDetailsSchema.class)))
    public SystemOrderModel get() {
        return model(order.view());
    }

    @PutMapping(path = "/system-order", version = "v1", consumes = MediaType.APPLICATION_JSON_VALUE)
    @Operation(summary = "Replace the system evaluation order (known systems only; prefix allowed)")
    @ApiResponse(
            responseCode = "200",
            content = @Content(
                    mediaType = HAL_FORMS,
                    schema = @Schema(implementation = SystemOrderModel.class)))
    @ApiResponse(
            responseCode = "400",
            content = @Content(mediaType = PROBLEM_JSON, schema = @Schema(implementation = ProblemDetailsSchema.class)))
    @ApiResponse(
            responseCode = "401",
            content = @Content(mediaType = PROBLEM_JSON, schema = @Schema(implementation = ProblemDetailsSchema.class)))
    @ApiResponse(
            responseCode = "403",
            content = @Content(mediaType = PROBLEM_JSON, schema = @Schema(implementation = ProblemDetailsSchema.class)))
    public SystemOrderModel put(@RequestBody SystemOrderRequest body) {
        return model(order.save(body == null ? null : body.systems()));
    }

    private SystemOrderModel model(java.util.List<String> systems) {
        SystemOrderModel model = new SystemOrderModel(systems);
        model.add(Affordances.of(Link.of(SYSTEM_ORDER))
                .afford(HttpMethod.PUT)
                .withInput(SystemOrderRequest.class)
                .withInputMediaType(MediaType.APPLICATION_JSON)
                .toLink());
        return model;
    }
}
