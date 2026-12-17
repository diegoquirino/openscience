package io.github.diegoquirino.veredito.api.v1;

import io.swagger.v3.oas.annotations.media.Schema;
import java.time.Instant;

@Schema(name = "EmailSettingsRequest", description = "Invite send settings; date-times are ISO-8601 instants (UTC).")
public record EmailSettingsRequest(
        @Schema(example = "CAAE 12345678.9.0000.0000") String caae,
        @Schema(requiredMode = Schema.RequiredMode.REQUIRED, example = "https://diegoquirino.cloud")
                String platformUrl,
        @Schema(example = "2026-12-21T03:00:00Z") Instant collectionStartAt,
        @Schema(example = "2027-01-09T02:59:00Z") Instant collectionEndAt,
        @Schema(example = "2026-12-28T15:00:00Z") Instant reminderAt,
        @Schema(requiredMode = Schema.RequiredMode.REQUIRED, allowableValues = {"submitted", "approved"},
                example = "submitted")
                String ethicsStatus,
        @Schema(requiredMode = Schema.RequiredMode.REQUIRED,
                example = "Comitê de Ética em Pesquisa do HUAC/UFCG")
                String ethicsCommittee,
        @Schema(requiredMode = Schema.RequiredMode.REQUIRED, example = "cep@huac.ufcg.edu.br")
                String ethicsEmail,
        @Schema(example = "huaccep@gmail.com") String ethicsEmailAlt,
        @Schema(requiredMode = Schema.RequiredMode.REQUIRED, example = "(83) 2101-5545") String ethicsPhone,
        @Schema(requiredMode = Schema.RequiredMode.REQUIRED, example = "de segunda a sexta, 8h–12h e 14h–17h")
                String ethicsHours,
        @Schema(requiredMode = Schema.RequiredMode.REQUIRED, example = "false") Boolean consentOfficial) {}
