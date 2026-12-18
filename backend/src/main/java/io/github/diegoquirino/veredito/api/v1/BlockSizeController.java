package io.github.diegoquirino.veredito.api.v1;

import static io.github.diegoquirino.veredito.api.ApiDocs.HAL_FORMS;
import static io.github.diegoquirino.veredito.api.ApiDocs.PROBLEM_JSON;

import io.github.diegoquirino.veredito.api.ProblemDetailsSchema;
import io.github.diegoquirino.veredito.config.BlockSizeService;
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

/** Administrator items-per-rater setting (spec 054). */
@RestController
@RequestMapping("/api/v1/administrator")
@Tag(name = "Administration")
public class BlockSizeController {

    static final String BLOCK_SIZE = "/api/v1/administrator/block-size";

    private final BlockSizeService blockSize;

    public BlockSizeController(BlockSizeService blockSize) {
        this.blockSize = blockSize;
    }

    @GetMapping(path = "/block-size", version = "v1")
    @Operation(summary = "Read the items-per-rater block size used for future imports")
    @ApiResponse(
            responseCode = "200",
            content = @Content(
                    mediaType = HAL_FORMS,
                    schema = @Schema(implementation = BlockSizeModel.class),
                    examples = @ExampleObject(value = """
                            {
                              "blockSize": 10,
                              "allowed": [5, 10, 15, 20, 25, 30],
                              "_links": {
                                "self": { "href": "/api/v1/administrator/block-size" }
                              }
                            }""")))
    @ApiResponse(
            responseCode = "401",
            content = @Content(mediaType = PROBLEM_JSON, schema = @Schema(implementation = ProblemDetailsSchema.class)))
    @ApiResponse(
            responseCode = "403",
            content = @Content(mediaType = PROBLEM_JSON, schema = @Schema(implementation = ProblemDetailsSchema.class)))
    public BlockSizeModel get() {
        return model(blockSize.current());
    }

    @PutMapping(path = "/block-size", version = "v1", consumes = MediaType.APPLICATION_JSON_VALUE)
    @Operation(
            summary = "Set items per rater (5, 10, 15, 20, 25 or 30); optionally recalculate unlabeled items")
    @ApiResponse(
            responseCode = "200",
            content = @Content(
                    mediaType = HAL_FORMS,
                    schema = @Schema(implementation = BlockSizeModel.class)))
    @ApiResponse(
            responseCode = "400",
            content = @Content(mediaType = PROBLEM_JSON, schema = @Schema(implementation = ProblemDetailsSchema.class)))
    @ApiResponse(
            responseCode = "401",
            content = @Content(mediaType = PROBLEM_JSON, schema = @Schema(implementation = ProblemDetailsSchema.class)))
    @ApiResponse(
            responseCode = "403",
            content = @Content(mediaType = PROBLEM_JSON, schema = @Schema(implementation = ProblemDetailsSchema.class)))
    public BlockSizeModel put(@RequestBody BlockSizeRequest body) {
        boolean recalculate = body != null && Boolean.TRUE.equals(body.recalculateUnlabeled());
        var saved = blockSize.save(body == null ? null : body.blockSize(), recalculate);
        return model(saved.blockSize(), saved.recalculatedItemCount(), saved.createdBlockCount());
    }

    private BlockSizeModel model(int size) {
        return model(size, null, null);
    }

    private BlockSizeModel model(int size, Integer recalculatedItemCount, Integer createdBlockCount) {
        BlockSizeModel model = new BlockSizeModel(size, recalculatedItemCount, createdBlockCount);
        model.add(Affordances.of(Link.of(BLOCK_SIZE))
                .afford(HttpMethod.PUT)
                .withInput(BlockSizeRequest.class)
                .withInputMediaType(MediaType.APPLICATION_JSON)
                .toLink());
        return model;
    }
}
