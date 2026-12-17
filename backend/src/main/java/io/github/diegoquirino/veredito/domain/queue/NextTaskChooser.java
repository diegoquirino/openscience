package io.github.diegoquirino.veredito.domain.queue;

import java.time.Instant;
import java.util.ArrayList;
import java.util.Collections;
import java.util.Comparator;
import java.util.HashMap;
import java.util.List;
import java.util.Map;
import java.util.Optional;
import java.util.Set;

/**
 * Picks the first free or expired task the participant can label. Candidates are ranked by
 * administrator system evaluation order (spec 051), then by {@code queue_position}. Own valid
 * reservations are resumed by the service before calling this chooser. Spec 042 also skips tasks
 * whose block shares any {@code item.system} with systems the participant already holds.
 */
public final class NextTaskChooser {

    private NextTaskChooser() {}

    /**
     * @param ordered candidates already sorted by {@code queue_position} ascending
     * @param heldBlockIds blocks where the participant already has any role (reserved or completed)
     * @param heldSystems systems of those held blocks (spec 042)
     * @param systemOrder administrator priority (earlier = preferred); empty keeps queue order only
     */
    public static Optional<Candidate> choose(
            List<Candidate> ordered,
            Set<Long> heldBlockIds,
            Set<String> heldSystems,
            Instant now,
            List<String> systemOrder) {
        for (Candidate candidate : rank(ordered, systemOrder)) {
            if (heldBlockIds.contains(candidate.blockId())) {
                continue;
            }
            if (!Collections.disjoint(heldSystems, candidate.systems())) {
                continue;
            }
            if (isFree(candidate) || isExpired(candidate, now)) {
                return Optional.of(candidate);
            }
        }
        return Optional.empty();
    }

    /** @deprecated use {@link #choose(List, Set, Set, Instant, List)} */
    public static Optional<Candidate> choose(
            List<Candidate> ordered, Set<Long> heldBlockIds, Set<String> heldSystems, Instant now) {
        return choose(ordered, heldBlockIds, heldSystems, now, List.of());
    }

    /** Ranks by system priority then queue position (spec 051). Package-visible for tests. */
    static List<Candidate> rank(List<Candidate> candidates, List<String> systemOrder) {
        if (candidates.isEmpty()) {
            return List.of();
        }
        if (systemOrder == null || systemOrder.isEmpty()) {
            return candidates;
        }
        Map<String, Integer> ranks = new HashMap<>();
        for (int i = 0; i < systemOrder.size(); i++) {
            ranks.putIfAbsent(systemOrder.get(i), i);
        }
        int unknown = systemOrder.size();
        List<Candidate> copy = new ArrayList<>(candidates);
        copy.sort(Comparator.comparingInt((Candidate c) -> minRank(c.systems(), ranks, unknown))
                .thenComparingInt(Candidate::queuePosition));
        return List.copyOf(copy);
    }

    private static int minRank(Set<String> systems, Map<String, Integer> ranks, int unknown) {
        if (systems == null || systems.isEmpty()) {
            return unknown;
        }
        int best = Integer.MAX_VALUE;
        for (String system : systems) {
            best = Math.min(best, ranks.getOrDefault(system, unknown));
        }
        return best;
    }

    private static boolean isFree(Candidate candidate) {
        return "free".equals(candidate.status());
    }

    private static boolean isExpired(Candidate candidate, Instant now) {
        return "reserved".equals(candidate.status())
                && candidate.expiresAt() != null
                && !candidate.expiresAt().isAfter(now);
    }

    /** Snapshot used by the chooser; mirrors the locked rows from persistence plus item systems. */
    public record Candidate(
            long taskId,
            long blockId,
            int role,
            int queuePosition,
            String status,
            Long participantId,
            Instant expiresAt,
            Set<String> systems) {}
}
