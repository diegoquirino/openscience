package io.github.diegoquirino.veredito.api.v1;

import io.github.diegoquirino.veredito.config.BlockSizeService;
import io.swagger.v3.oas.annotations.media.Schema;
import java.util.List;
import org.springframework.hateoas.RepresentationModel;

@Schema(name = "BlockSize", description = "Items per rater block for future imports (specs 054 and 059).")
public class BlockSizeModel extends RepresentationModel<BlockSizeModel> {

    private final int blockSize;
    private final List<Integer> allowed;
    private final Integer recalculatedItemCount;
    private final Integer createdBlockCount;

    public BlockSizeModel(int blockSize) {
        this(blockSize, null, null);
    }

    public BlockSizeModel(int blockSize, Integer recalculatedItemCount, Integer createdBlockCount) {
        this.blockSize = blockSize;
        this.allowed = BlockSizeService.ALLOWED;
        this.recalculatedItemCount = recalculatedItemCount;
        this.createdBlockCount = createdBlockCount;
    }

    public int getBlockSize() {
        return blockSize;
    }

    @Schema(description = "Allowed values for PUT: 5, 10, 15, 20, 25, 30.")
    public List<Integer> getAllowed() {
        return allowed;
    }

    @Schema(description = "Present when PUT asked to recalculate unlabeled items.")
    public Integer getRecalculatedItemCount() {
        return recalculatedItemCount;
    }

    @Schema(description = "Present when PUT asked to recalculate unlabeled items.")
    public Integer getCreatedBlockCount() {
        return createdBlockCount;
    }
}
