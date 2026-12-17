package io.github.diegoquirino.veredito.invite;

import static org.assertj.core.api.Assertions.assertThat;

import io.github.diegoquirino.veredito.persistence.InviteSettingsRepository.InviteSettings;
import java.time.Instant;
import org.junit.jupiter.api.Test;

class InviteTemplateRendererTest {

    @Test
    void substitutesEthicsPlaceholdersForSubmittedAndProvisional() {
        InviteSettings settings = settings(EthicsStatus.SUBMITTED, false);
        String body = InviteTemplateRenderer.render(
                "A pesquisa {{ethics_status_phrase}} {{ethics_committee}} ({{caae}}). TCLE {{tcle_status}}. "
                        + "{{ethics_email}} / {{ethics_email_alt}} / {{ethics_phone}} / {{ethics_hours}}",
                "Ana",
                settings);
        assertThat(body)
                .contains("foi submetida ao")
                .contains("Comitê de Ética em Pesquisa do HUAC/UFCG")
                .contains("provisório")
                .contains("cep@huac.ufcg.edu.br")
                .contains("huaccep@gmail.com")
                .doesNotContain("{{");
    }

    @Test
    void substitutesApprovedAndOfficial() {
        InviteSettings settings = settings(EthicsStatus.APPROVED, true);
        String body = InviteTemplateRenderer.render(
                "{{ethics_status_phrase}} · {{tcle_status}}", "Ana", settings);
        assertThat(body).isEqualTo("foi aprovada pelo · oficial");
    }

    private static InviteSettings settings(EthicsStatus status, boolean official) {
        return new InviteSettings(
                "CAAE 1",
                "https://example.test",
                Instant.parse("2026-12-21T03:00:00Z"),
                Instant.parse("2027-01-09T02:59:00Z"),
                Instant.parse("2026-12-28T15:00:00Z"),
                status,
                "Comitê de Ética em Pesquisa do HUAC/UFCG",
                "cep@huac.ufcg.edu.br",
                "huaccep@gmail.com",
                "(83) 2101-5545",
                "de segunda a sexta, 8h–12h e 14h–17h",
                official);
    }
}
