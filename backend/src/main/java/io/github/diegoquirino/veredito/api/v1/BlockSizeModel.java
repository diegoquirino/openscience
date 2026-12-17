package io.github.diegoquirino.veredito.api.v1;

import io.github.diegoquirino.veredito.config.BlockSizeService;
import io.swagger.v3.oas.annotations.media.Schema;
import java.util.List;
import org.springframework.hateoas.RepresentationModel;

@Schema(name = "BlockSize", description = "Items per rater block for future imports (spec 054).")
public class BlockSizeModel extends RepresentationModel<BlockSizeModel> {

    private final int blockSize;
    private final List<Integer> allowed;

    public BlockSizeModel(int blockSize) {
        this.blockSize = blockSize;
        this.allowed = BlockSizeService.ALLOWED;
    }

    public int getBlockSize() {
        return blockSize;
    }

    @Schema(description = "Allowed values for PUT: 5, 10, 15, 20, 25, 30.")
    public List<Integer> getAllowed() {
        return allowed;
    }
}
