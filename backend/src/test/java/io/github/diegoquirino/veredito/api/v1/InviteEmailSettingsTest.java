package io.github.diegoquirino.veredito.api.v1;

import static org.assertj.core.api.Assertions.assertThat;
import static org.hamcrest.Matchers.equalTo;
import static org.hamcrest.Matchers.nullValue;

import io.github.diegoquirino.veredito.support.ApiTestBase;
import io.github.diegoquirino.veredito.support.MailpitClient.Message;
import io.restassured.response.Response;
import java.util.Map;
import org.junit.jupiter.api.BeforeEach;
import org.junit.jupiter.api.Test;

/** Spec 031: admin date-time settings round-trip and inicial invite after profile. */
class InviteEmailSettingsTest extends ApiTestBase {

    @BeforeEach
    void clearMailbox() {
        mailpit.clear();
    }

    @Test
    void administratorCanRoundTripDateAndTimeSettings() {
        String admin = administratorSession();
        String href = href(as(admin).get("/api/v1"), "email-settings");

        as(admin).get(href).then().statusCode(200).body("platformUrl", equalTo("https://diegoquirino.cloud"));

        as(admin).contentType("application/json")
                .body(settingsBody(
                        "CAAE 99999999.9.0001.5188",
                        "https://example.test/veredito",
                        "2026-12-22T12:30:00Z",
                        "2027-01-10T23:45:00Z",
                        "2026-12-29T18:15:00Z",
                        "approved",
                        "Comitê de Ética em Pesquisa do HUAC/UFCG",
                        "cep@huac.ufcg.edu.br",
                        "huaccep@gmail.com",
                        "(83) 2101-5545",
                        "de segunda a sexta, 8h–12h e 14h–17h",
                        true))
                .put(href)
                .then().statusCode(200)
                .body("caae", equalTo("CAAE 99999999.9.0001.5188"))
                .body("platformUrl", equalTo("https://example.test/veredito"))
                .body("collectionStartAt", equalTo("2026-12-22T12:30:00Z"))
                .body("collectionEndAt", equalTo("2027-01-10T23:45:00Z"))
                .body("reminderAt", equalTo("2026-12-29T18:15:00Z"))
                .body("ethicsStatus", equalTo("approved"))
                .body("consentOfficial", equalTo(true));

        as(admin).get(href)
                .then().statusCode(200)
                .body("collectionStartAt", equalTo("2026-12-22T12:30:00Z"))
                .body("reminderAt", equalTo("2026-12-29T18:15:00Z"))
                .body("collectionEndAt", equalTo("2027-01-10T23:45:00Z"))
                .body("ethicsStatus", equalTo("approved"))
                .body("consentOfficial", equalTo(true));

        as(admin).contentType("application/json")
                .body(settingsBody(
                        "x",
                        "https://ok.example",
                        "2027-01-10T00:00:00Z",
                        "2027-01-09T00:00:00Z",
                        "2027-01-05T00:00:00Z",
                        "submitted",
                        "CEP",
                        "cep@example.com",
                        null,
                        "1",
                        "8h",
                        false))
                .put(href)
                .then().statusCode(400);
    }

    private static Map<String, Object> settingsBody(
            String caae,
            String platformUrl,
            String collectionStartAt,
            String collectionEndAt,
            String reminderAt,
            String ethicsStatus,
            String ethicsCommittee,
            String ethicsEmail,
            String ethicsEmailAlt,
            String ethicsPhone,
            String ethicsHours,
            boolean consentOfficial) {
        Map<String, Object> body = new java.util.LinkedHashMap<>();
        body.put("caae", caae);
        body.put("platformUrl", platformUrl);
        body.put("collectionStartAt", collectionStartAt);
        body.put("collectionEndAt", collectionEndAt);
        body.put("reminderAt", reminderAt);
        body.put("ethicsStatus", ethicsStatus);
        body.put("ethicsCommittee", ethicsCommittee);
        body.put("ethicsEmail", ethicsEmail);
        body.put("ethicsEmailAlt", ethicsEmailAlt);
        body.put("ethicsPhone", ethicsPhone);
        body.put("ethicsHours", ethicsHours);
        body.put("consentOfficial", consentOfficial);
        return body;
    }

    @Test
    void profileCompletionSendsInicialOnce() {
        String email = "invite-" + System.nanoTime() + "@example.com";
        String token = signIn("Maria Silva", email, "pt-BR");
        mailpit.clear();

        Response onboarding = as(token).get(href(as(token).get("/api/v1"), "onboarding"));
        as(token).contentType("application/json")
                .body(Map.of(
                        "name", "Maria Silva",
                        "skill", "developer",
                        "organization", "ufcg"))
                .put(href(onboarding, "skill"))
                .then().statusCode(200);

        Message first = mailpit.latestTo(email);
        assertThat(first.subject()).contains("pesquisa");
        assertThat(first.text()).contains("Maria Silva");
        assertThat(first.text()).contains("https://diegoquirino.cloud");

        InstantSentAt sentAt = sentAt(email);
        assertThat(sentAt.inicial()).isNotNull();
        assertThat(mailpit.countTo(email)).isEqualTo(1);

        as(token).contentType("application/json")
                .body(Map.of(
                        "name", "Maria Silva",
                        "skill", "test_engineer",
                        "organization", "ufcg"))
                .put(href(onboarding, "skill"))
                .then().statusCode(200);

        assertThat(mailpit.countTo(email)).isEqualTo(1);
        assertThat(sentAt(email).inicial()).isEqualTo(sentAt.inicial());
    }

    @Test
    void smtpFailureLeavesInicialUnsetForRetry() {
        String email = "invite-fail-" + System.nanoTime() + "@example.com";
        String token = signIn("Joao Lima", email, "pt-BR");
        mailpit.clear();
        mailSender.failing(true);

        Response onboarding = as(token).get(href(as(token).get("/api/v1"), "onboarding"));
        as(token).contentType("application/json")
                .body(Map.of(
                        "name", "Joao Lima",
                        "skill", "developer",
                        "organization", "ufcg"))
                .put(href(onboarding, "skill"))
                .then().statusCode(200);

        assertThat(sentAt(email).inicial()).isNull();
        assertThat(mailpit.countTo(email)).isEqualTo(0);

        mailSender.failing(false);
        as(token).contentType("application/json")
                .body(Map.of(
                        "name", "Joao Lima",
                        "skill", "test_engineer",
                        "organization", "ufcg"))
                .put(href(onboarding, "skill"))
                .then().statusCode(200);

        Message retry = mailpit.latestTo(email);
        assertThat(retry.text()).contains("Joao Lima");
        assertThat(sentAt(email).inicial()).isNotNull();
    }

    @Test
    void participantCannotReadEmailSettings() {
        as(participantSession()).get("/api/v1/administrator/email-settings").then().statusCode(403);
        entryPoint().then().body("_links.'vd:email-settings'.href", nullValue());
    }

    private InstantSentAt sentAt(String email) {
        Map<String, Object> row = jdbc.sql("""
                        SELECT invite_inicial_sent_at FROM participant WHERE email = ?""")
                .param(normalized(email))
                .query()
                .singleRow();
        Object value = row.get("invite_inicial_sent_at");
        return new InstantSentAt(value == null ? null : value.toString());
    }

    private record InstantSentAt(String inicial) {}
}
