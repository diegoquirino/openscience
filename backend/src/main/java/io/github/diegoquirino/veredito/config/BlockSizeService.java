package io.github.diegoquirino.veredito.config;

import io.github.diegoquirino.veredito.api.ProblemException;
import io.github.diegoquirino.veredito.api.ProblemType;
import io.github.diegoquirino.veredito.config.BlockRecalculateService.Result;
import io.github.diegoquirino.veredito.persistence.ConfigRepository;
import java.time.Clock;
import java.util.List;
import java.util.Set;
import org.springframework.stereotype.Service;
import org.springframework.transaction.annotation.Transactional;

/** Administrator-configurable items per rater (`config.block_size`, specs 054 and 059). */
@Service
public class BlockSizeService {

    /** Allowed values for the admin UI and PUT validation. */
    public static final List<Integer> ALLOWED = List.of(5, 10, 15, 20, 25, 30);

    private static final Set<Integer> ALLOWED_SET = Set.copyOf(ALLOWED);

    private final ConfigRepository config;
    private final BlockRecalculateService recalculate;
    private final Clock clock;

    public BlockSizeService(ConfigRepository config, BlockRecalculateService recalculate, Clock clock) {
        this.config = config;
        this.recalculate = recalculate;
        this.clock = clock;
    }

    public record SaveResult(int blockSize, Integer recalculatedItemCount, Integer createdBlockCount) {}

    @Transactional(readOnly = true)
    public int current() {
        return config.blockSize();
    }

    @Transactional
    public SaveResult save(Integer blockSize, boolean recalculateUnlabeled) {
        if (blockSize == null || !ALLOWED_SET.contains(blockSize)) {
            throw new ProblemException(ProblemType.INVALID_REQUEST);
        }
        config.updateBlockSize(blockSize, clock.instant());
        if (!recalculateUnlabeled) {
            return new SaveResult(blockSize, null, null);
        }
        Result result = recalculate.recalculate(blockSize);
        return new SaveResult(blockSize, result.recalculatedItemCount(), result.createdBlockCount());
    }
}
