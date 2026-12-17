package io.github.diegoquirino.veredito.dashboard;

import io.github.diegoquirino.veredito.dashboard.DashboardQuery.LabelPreviewFact;
import io.github.diegoquirino.veredito.dashboard.DashboardQuery.ReservationRow;
import io.github.diegoquirino.veredito.domain.dashboard.DashboardProgress;
import io.github.diegoquirino.veredito.domain.dashboard.EmailQuota;
import io.github.diegoquirino.veredito.domain.dashboard.LanguageTally;
import io.github.diegoquirino.veredito.domain.dashboard.ParticipantTotals;
import io.github.diegoquirino.veredito.withdrawal.EmailQuotaService;
import java.time.Clock;
import java.time.Instant;
import java.util.ArrayList;
import java.util.LinkedHashMap;
import java.util.List;
import java.util.Map;
import java.util.Objects;
import org.springframework.stereotype.Service;
import org.springframework.transaction.annotation.Transactional;

/** Builds the progress snapshot of spec 010; read-only, regenerated on each call from one instant. */
@Service
public class DashboardService {

    /** A reserved task; {@code expired} when its expiry is not after the snapshot instant. */
    public record Reservation(
            String pseudonym, String system, int block, int role, long draftCount, Instant expiresAt, boolean expired) {}

    /** Participant totals and the completed-task shares. */
    public record Participants(ParticipantTotals totals, List<ParticipantTotals.Contributor> completedByPseudonym) {}

    /** Final impact and maintenance codes of one rater for a preview row (spec 053). */
    public record LabelChoice(String changeImpact, String maintenanceOperation) {}

    /** One export-style summary row for the label preview. */
    public record LabelPreviewRow(
            String editKey,
            String uc,
            String kind,
            String field,
            LabelChoice rater1,
            LabelChoice rater2,
            Boolean agree) {}

    /** Items of one system for the label preview screen (spec 056). */
    public record LabelPreviewSystem(String system, List<LabelPreviewRow> rows) {}

    /** Dedicated label-preview payload (moved off the dashboard in spec 056). */
    public record LabelPreviewView(Instant generatedAt, List<LabelPreviewSystem> systems) {}

    /** The whole snapshot. */
    public record Snapshot(
            Instant generatedAt,
            Integer firstFreeQueuePosition,
            List<DashboardProgress.Row> progress,
            List<Reservation> reservations,
            Participants participants,
            List<LanguageTally.Row> languages,
            EmailQuota emailQuota) {

        /** Whether any item was imported; otherwise every number is zero and the UI offers the import. */
        public boolean empty() {
            return progress.get(0).items() == 0;
        }
    }

    private final DashboardQuery query;
    private final EmailQuotaService emailQuota;
    private final Clock clock;

    public DashboardService(DashboardQuery query, EmailQuotaService emailQuota, Clock clock) {
        this.query = query;
        this.emailQuota = emailQuota;
        this.clock = clock;
    }

    @Transactional(readOnly = true)
    public Snapshot snapshot() {
        Instant now = clock.instant();
        DashboardProgress.Result progress = DashboardProgress.build(query.blocks(), query.tasks(), now);
        List<Reservation> reservations = query.reservations().stream()
                .map(row -> reservation(row, now))
                .toList();
        Participants participants = new Participants(
                ParticipantTotals.of(query.participants()),
                ParticipantTotals.contributors(query.completedByPseudonym()));
        List<LanguageTally.Row> languages =
                LanguageTally.rows(query.preferredLanguages(), query.finalResponseLanguages());
        return new Snapshot(
                now,
                progress.firstFreeQueuePosition(),
                progress.rows(),
                reservations,
                participants,
                languages,
                emailQuota.current());
    }

    /** Lean Av1/Av2 classification preview for the dedicated admin screen (spec 056). */
    @Transactional(readOnly = true)
    public LabelPreviewView labelPreviewView() {
        Instant now = clock.instant();
        return new LabelPreviewView(now, labelPreview(query.labelPreviewFacts()));
    }

    private static Reservation reservation(ReservationRow row, Instant now) {
        return new Reservation(row.pseudonym(), row.system(), row.block(), row.role(), row.draftCount(),
                row.expiresAt(), !row.expiresAt().isAfter(now));
    }

    static List<LabelPreviewSystem> labelPreview(List<LabelPreviewFact> facts) {
        Map<String, List<LabelPreviewRow>> bySystem = new LinkedHashMap<>();
        for (LabelPreviewFact fact : facts) {
            LabelChoice rater1 = choice(fact.rater1Impact(), fact.rater1Operation());
            LabelChoice rater2 = choice(fact.rater2Impact(), fact.rater2Operation());
            bySystem
                    .computeIfAbsent(fact.system(), key -> new ArrayList<>())
                    .add(new LabelPreviewRow(
                            fact.editKey(),
                            fact.uc(),
                            fact.kind(),
                            fact.field(),
                            rater1,
                            rater2,
                            agree(rater1, rater2)));
        }
        List<LabelPreviewSystem> systems = new ArrayList<>(bySystem.size());
        bySystem.forEach((system, rows) -> systems.add(new LabelPreviewSystem(system, List.copyOf(rows))));
        return List.copyOf(systems);
    }

    private static LabelChoice choice(String impact, String operation) {
        if (impact == null || operation == null) {
            return null;
        }
        return new LabelChoice(impact, operation);
    }

    /** True when both sides completed with the same pair; false when they differ; null if either is missing. */
    static Boolean agree(LabelChoice rater1, LabelChoice rater2) {
        if (rater1 == null || rater2 == null) {
            return null;
        }
        return Objects.equals(rater1.changeImpact(), rater2.changeImpact())
                && Objects.equals(rater1.maintenanceOperation(), rater2.maintenanceOperation());
    }
}
