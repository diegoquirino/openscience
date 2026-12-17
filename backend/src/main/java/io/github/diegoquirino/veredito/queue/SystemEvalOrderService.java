package io.github.diegoquirino.veredito.queue;

import io.github.diegoquirino.veredito.api.ProblemException;
import io.github.diegoquirino.veredito.api.ProblemType;
import io.github.diegoquirino.veredito.persistence.ConfigRepository;
import io.github.diegoquirino.veredito.persistence.ItemRepository;
import java.time.Clock;
import java.time.Instant;
import java.util.ArrayList;
import java.util.HashSet;
import java.util.LinkedHashSet;
import java.util.List;
import java.util.Set;
import org.springframework.stereotype.Service;
import org.springframework.transaction.annotation.Transactional;

/** Administrator-ordered system priority for next-task selection (spec 051). */
@Service
public class SystemEvalOrderService {

    private final ConfigRepository config;
    private final ItemRepository items;
    private final Clock clock;

    public SystemEvalOrderService(ConfigRepository config, ItemRepository items, Clock clock) {
        this.config = config;
        this.items = items;
        this.clock = clock;
    }

    /** Merged view: saved order first (known systems only), then remaining first-seen systems. */
    @Transactional(readOnly = true)
    public List<String> view() {
        return merge(config.systemEvalOrder(), items.listDistinctSystems());
    }

    /**
     * Replaces the stored order. Every name must exist among imported systems; duplicates are refused.
     * A prefix is allowed; omitted known systems appear after on the next {@link #view()}.
     */
    @Transactional
    public List<String> save(List<String> systems) {
        List<String> known = items.listDistinctSystems();
        List<String> cleaned = validate(systems, known);
        Instant now = clock.instant();
        config.updateSystemEvalOrder(cleaned, now);
        return merge(cleaned, known);
    }

    static List<String> merge(List<String> saved, List<String> known) {
        if (known.isEmpty()) {
            return List.of();
        }
        Set<String> knownSet = new HashSet<>(known);
        LinkedHashSet<String> merged = new LinkedHashSet<>();
        if (saved != null) {
            for (String system : saved) {
                if (knownSet.contains(system)) {
                    merged.add(system);
                }
            }
        }
        merged.addAll(known);
        return List.copyOf(merged);
    }

    private static List<String> validate(List<String> systems, List<String> known) {
        if (systems == null) {
            throw new ProblemException(ProblemType.INVALID_REQUEST);
        }
        Set<String> knownSet = Set.copyOf(known);
        Set<String> seen = new HashSet<>();
        List<String> cleaned = new ArrayList<>(systems.size());
        for (String system : systems) {
            if (system == null || system.isBlank()) {
                throw new ProblemException(ProblemType.INVALID_REQUEST);
            }
            String name = system.strip();
            if (!knownSet.contains(name) || !seen.add(name)) {
                throw new ProblemException(ProblemType.INVALID_REQUEST);
            }
            cleaned.add(name);
        }
        return List.copyOf(cleaned);
    }
}
