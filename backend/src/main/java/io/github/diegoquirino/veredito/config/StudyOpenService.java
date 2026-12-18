package io.github.diegoquirino.veredito.config;

import io.github.diegoquirino.veredito.persistence.ConfigRepository;
import java.time.Clock;
import org.springframework.stereotype.Service;
import org.springframework.transaction.annotation.Transactional;

/** Administrator study-open flag (`config.study_open`, spec 058). */
@Service
public class StudyOpenService {

    private final ConfigRepository config;
    private final Clock clock;

    public StudyOpenService(ConfigRepository config, Clock clock) {
        this.config = config;
        this.clock = clock;
    }

    @Transactional(readOnly = true)
    public boolean current() {
        return config.studyOpen();
    }

    @Transactional
    public boolean save(boolean studyOpen) {
        config.updateStudyOpen(studyOpen, clock.instant());
        return studyOpen;
    }
}
