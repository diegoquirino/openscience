package io.github.diegoquirino.veredito.invite;

import io.github.diegoquirino.veredito.persistence.InviteSettingsRepository.InviteSettings;
import java.time.Instant;
import java.time.ZoneId;
import java.time.format.DateTimeFormatter;
import java.util.Locale;
import java.util.Objects;

/**
 * Substitutes invite template placeholders (specs 031 and 047):
 * {{nome}}, {{caae}}, {{url}}, {{coleta_inicio}}, {{coleta_fim}},
 * {{ethics_status_phrase}}, {{ethics_committee}}, {{ethics_email}}, {{ethics_email_alt}},
 * {{ethics_phone}}, {{ethics_hours}}, {{tcle_status}}.
 */
public final class InviteTemplateRenderer {

    private static final ZoneId DISPLAY_ZONE = ZoneId.of("America/Sao_Paulo");
    private static final DateTimeFormatter DISPLAY =
            DateTimeFormatter.ofPattern("dd/MM/yyyy HH:mm", Locale.ROOT).withZone(DISPLAY_ZONE);

    private InviteTemplateRenderer() {}

    public static String render(String template, String nome, InviteSettings settings) {
        String text = Objects.requireNonNullElse(template, "");
        text = text.replace("{{nome}}", Objects.requireNonNullElse(nome, ""));
        text = text.replace("{{caae}}", Objects.requireNonNullElse(settings.caae(), ""));
        text = text.replace("{{url}}", Objects.requireNonNullElse(settings.platformUrl(), ""));
        text = text.replace("{{coleta_inicio}}", format(settings.collectionStartAt()));
        text = text.replace("{{coleta_fim}}", format(settings.collectionEndAt()));
        EthicsStatus status = settings.ethicsStatus() == null ? EthicsStatus.SUBMITTED : settings.ethicsStatus();
        text = text.replace("{{ethics_status_phrase}}", status.statusPhrasePtBr());
        text = text.replace("{{ethics_committee}}", Objects.requireNonNullElse(settings.ethicsCommittee(), ""));
        text = text.replace("{{ethics_email}}", Objects.requireNonNullElse(settings.ethicsEmail(), ""));
        text = text.replace("{{ethics_email_alt}}", Objects.requireNonNullElse(settings.ethicsEmailAlt(), ""));
        text = text.replace("{{ethics_phone}}", Objects.requireNonNullElse(settings.ethicsPhone(), ""));
        text = text.replace("{{ethics_hours}}", Objects.requireNonNullElse(settings.ethicsHours(), ""));
        text = text.replace("{{tcle_status}}", settings.consentOfficial() ? "oficial" : "provisório");
        return text;
    }

    private static String format(Instant instant) {
        return instant == null ? "" : DISPLAY.format(instant);
    }
}
