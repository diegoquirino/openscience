package io.github.diegoquirino.veredito.api.v1;

import io.swagger.v3.oas.annotations.media.Schema;
import org.springframework.hateoas.RepresentationModel;

@Schema(name = "StudyOpen", description = "Whether TCLE and labeling are open (spec 058).")
public class StudyOpenModel extends RepresentationModel<StudyOpenModel> {

    private final boolean studyOpen;

    public StudyOpenModel(boolean studyOpen) {
        this.studyOpen = studyOpen;
    }

    public boolean isStudyOpen() {
        return studyOpen;
    }
}
