package io.github.diegoquirino.veredito.invite;

import java.util.Locale;
import java.util.Optional;

/** Research ethics committee status stored in config (spec 047). */
public enum EthicsStatus {
    SUBMITTED("submitted"),
    APPROVED("approved");

    private final String code;

    EthicsStatus(String code) {
        this.code = code;
    }

    public String code() {
        return code;
    }

    /** Pt-BR fragment used in invite templates before the committee name. */
    public String statusPhrasePtBr() {
        return switch (this) {
            case APPROVED -> "foi aprovada pelo";
            case SUBMITTED -> "foi submetida ao";
        };
    }

    public static Optional<EthicsStatus> fromCode(String raw) {
        if (raw == null || raw.isBlank()) {
            return Optional.empty();
        }
        String code = raw.trim().toLowerCase(Locale.ROOT);
        for (EthicsStatus value : values()) {
            if (value.code.equals(code)) {
                return Optional.of(value);
            }
        }
        return Optional.empty();
    }
}
