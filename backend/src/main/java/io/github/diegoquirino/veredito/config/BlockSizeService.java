package io.github.diegoquirino.veredito.config;

import io.github.diegoquirino.veredito.api.ProblemException;
import io.github.diegoquirino.veredito.api.ProblemType;
import io.github.diegoquirino.veredito.persistence.ConfigRepository;
import java.time.Clock;
import java.util.List;
import java.util.Set;
import org.springframework.stereotype.Service;
import org.springframework.transaction.annotation.Transactional;

/** Administrator-configurable items per rater (`config.block_size`, spec 054). */
@Service
public class BlockSizeService {

    /** Allowed values for the admin UI and PUT validation. */
    public static final List<Integer> ALLOWED = List.of(5, 10, 15, 20, 25, 30);

    private static final Set<Integer> ALLOWED_SET = Set.copyOf(ALLOWED);

    private final ConfigRepository config;
    private final Clock clock;

    public BlockSizeService(ConfigRepository config, Clock clock) {
        this.config = config;
        this.clock = clock;
    }

    @Transactional(readOnly = true)
    public int current() {
        return config.blockSize();
    }

    @Transactional
    public int save(Integer blockSize) {
        if (blockSize == null || !ALLOWED_SET.contains(blockSize)) {
            throw new ProblemException(ProblemType.INVALID_REQUEST);
        }
        config.updateBlockSize(blockSize, clock.instant());
        return blockSize;
    }
}
