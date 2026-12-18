package io.github.diegoquirino.veredito.api.v1;

/** PUT body for {@code /api/v1/administrator/block-size}. */
public record BlockSizeRequest(Integer blockSize, Boolean recalculateUnlabeled) {

    public BlockSizeRequest(Integer blockSize) {
        this(blockSize, false);
    }
}
