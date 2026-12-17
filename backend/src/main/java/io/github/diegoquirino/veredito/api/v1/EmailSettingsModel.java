package io.github.diegoquirino.veredito.api.v1;

import io.github.diegoquirino.veredito.persistence.InviteSettingsRepository.InviteSettings;
import io.swagger.v3.oas.annotations.media.Schema;
import java.time.Instant;
import org.springframework.hateoas.RepresentationModel;

@Schema(name = "EmailSettings", description = "Invite send settings with ethics and consent flags (UTC instants).")
public class EmailSettingsModel extends RepresentationModel<EmailSettingsModel> {

    private final String caae;
    private final String platformUrl;
    private final Instant collectionStartAt;
    private final Instant collectionEndAt;
    private final Instant reminderAt;
    private final String ethicsStatus;
    private final String ethicsCommittee;
    private final String ethicsEmail;
    private final String ethicsEmailAlt;
    private final String ethicsPhone;
    private final String ethicsHours;
    private final boolean consentOfficial;

    public EmailSettingsModel(InviteSettings settings) {
        this.caae = settings.caae();
        this.platformUrl = settings.platformUrl();
        this.collectionStartAt = settings.collectionStartAt();
        this.collectionEndAt = settings.collectionEndAt();
        this.reminderAt = settings.reminderAt();
        this.ethicsStatus = settings.ethicsStatus().code();
        this.ethicsCommittee = settings.ethicsCommittee();
        this.ethicsEmail = settings.ethicsEmail();
        this.ethicsEmailAlt = settings.ethicsEmailAlt();
        this.ethicsPhone = settings.ethicsPhone();
        this.ethicsHours = settings.ethicsHours();
        this.consentOfficial = settings.consentOfficial();
    }

    public String getCaae() {
        return caae;
    }

    public String getPlatformUrl() {
        return platformUrl;
    }

    public Instant getCollectionStartAt() {
        return collectionStartAt;
    }

    public Instant getCollectionEndAt() {
        return collectionEndAt;
    }

    public Instant getReminderAt() {
        return reminderAt;
    }

    public String getEthicsStatus() {
        return ethicsStatus;
    }

    public String getEthicsCommittee() {
        return ethicsCommittee;
    }

    public String getEthicsEmail() {
        return ethicsEmail;
    }

    public String getEthicsEmailAlt() {
        return ethicsEmailAlt;
    }

    public String getEthicsPhone() {
        return ethicsPhone;
    }

    public String getEthicsHours() {
        return ethicsHours;
    }

    public boolean isConsentOfficial() {
        return consentOfficial;
    }
}
