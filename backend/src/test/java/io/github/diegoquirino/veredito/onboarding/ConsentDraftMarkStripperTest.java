package io.github.diegoquirino.veredito.onboarding;

import static org.assertj.core.api.Assertions.assertThat;

import org.junit.jupiter.api.Test;

class ConsentDraftMarkStripperTest {

    private static final String PT =
            """
            TERMO DE CONSENTIMENTO LIVRE E ESCLARECIDO - FIXTURE / RASCUNHO DEV - NÃO APROVADO PELO CEP

            Este texto é rascunho para staging/dev-local, alinhado ao pacote CEP-TCLE. Não é o termo definitivo e não foi aprovado pelo Comitê de Ética em Pesquisa (CEP).

            TERMO DE CONSENTIMENTO LIVRE E ESCLARECIDO (TCLE)
            Corpo do termo.

            Marcação interna: rascunho para submissão CEP — NÃO APROVADO PELO CEP. Coleta com participantes reais somente após aprovação.""";

    @Test
    void leavesTextUnchangedWhenNotOfficial() {
        assertThat(ConsentDraftMarkStripper.apply(PT, false)).isEqualTo(PT);
    }

    @Test
    void stripsPortugueseDraftMarksWhenOfficial() {
        String out = ConsentDraftMarkStripper.apply(PT, true);
        assertThat(out)
                .startsWith("TERMO DE CONSENTIMENTO LIVRE E ESCLARECIDO\n")
                .contains("TERMO DE CONSENTIMENTO LIVRE E ESCLARECIDO (TCLE)")
                .contains("Corpo do termo.")
                .doesNotContain("FIXTURE")
                .doesNotContain("NÃO APROVADO PELO CEP")
                .doesNotContain("Marcação interna")
                .doesNotContain("rascunho para staging");
    }

    @Test
    void stripsEnglishAndSpanishDraftPhrasesWhenOfficial() {
        String en =
                "INFORMED CONSENT FORM - FIXTURE / DEV DRAFT - NOT APPROVED BY THE CEP\n\n"
                        + "This is a translation; the Portuguese (Brazil) text is the reference version. This draft is for staging/dev-local only and was not approved by the research ethics committee (CEP). It mirrors the CEP-TCLE virtual-environment draft (Oficio Circular 02/2021, CNS 466/2012, LGPD).\n\nBody.";
        String es =
                "FORMULARIO DE CONSENTIMIENTO INFORMADO - FIXTURE / BORRADOR DEV - NO APROBADO POR EL CEP\n\n"
                        + "Esta es una traducción; la versión de referencia es la portuguesa (Brasil). Este borrador es solo para staging/dev-local y no fue aprobado por el comité de ética (CEP). Refleja el borrador CEP-TCLE de ambiente virtual (Oficio Circular 02/2021, CNS 466/2012, LGPD).\n\nCuerpo.";

        assertThat(ConsentDraftMarkStripper.apply(en, true))
                .startsWith("INFORMED CONSENT FORM\n")
                .contains("This is a translation; the Portuguese (Brazil) text is the reference version.")
                .doesNotContain("FIXTURE")
                .doesNotContain("staging/dev-local")
                .contains("Body.");
        assertThat(ConsentDraftMarkStripper.apply(es, true))
                .startsWith("FORMULARIO DE CONSENTIMIENTO INFORMADO\n")
                .contains("Esta es una traducción; la versión de referencia es la portuguesa (Brasil).")
                .doesNotContain("FIXTURE")
                .doesNotContain("staging/dev-local")
                .contains("Cuerpo.");
    }

    @Test
    void stripsPrehomologDraftMarksWhenOfficial() {
        String pt =
                """
                TERMO DE CONSENTIMENTO LIVRE E ESCLARECIDO - PREHOMOLOG-1 / RASCUNHO PRÉ-HOMOLOGAÇÃO - NÃO APROVADO PELO CEP

                Este texto é rascunho para pré-homologação em produção, alinhado ao pacote CEP-TCLE. Não é o termo definitivo e não foi aprovado pelo Comitê de Ética em Pesquisa (CEP).

                TERMO DE CONSENTIMENTO LIVRE E ESCLARECIDO (TCLE)
                Corpo do termo.

                Marcação interna: pré-homologação produção — NÃO APROVADO PELO CEP. Coleta com participantes reais somente após aprovação.""";
        String en =
                "INFORMED CONSENT FORM - PREHOMOLOG-1 / PRE-HOMOLOGATION DRAFT - NOT APPROVED BY THE CEP\n\n"
                        + "This is a translation; the Portuguese (Brazil) text is the reference version. This draft is for production pre-homologation only and was not approved by the research ethics committee (CEP). It mirrors the CEP-TCLE virtual-environment draft (Oficio Circular 02/2021, CNS 466/2012, LGPD).\n\nBody.";
        String es =
                "FORMULARIO DE CONSENTIMIENTO INFORMADO - PREHOMOLOG-1 / BORRADOR PRE-HOMOLOGACIÓN - NO APROBADO POR EL CEP\n\n"
                        + "Esta es una traducción; la versión de referencia es la portuguesa (Brasil). Este borrador es solo para pre-homologación en producción y no fue aprobado por el comité de ética (CEP). Refleja el borrador CEP-TCLE de ambiente virtual (Oficio Circular 02/2021, CNS 466/2012, LGPD).\n\nCuerpo.";

        assertThat(ConsentDraftMarkStripper.apply(pt, false)).isEqualTo(pt);
        assertThat(ConsentDraftMarkStripper.apply(pt, true))
                .startsWith("TERMO DE CONSENTIMENTO LIVRE E ESCLARECIDO\n")
                .contains("Corpo do termo.")
                .doesNotContain("PREHOMOLOG")
                .doesNotContain("NÃO APROVADO PELO CEP")
                .doesNotContain("Marcação interna")
                .doesNotContain("Coleta com participantes reais somente após aprovação")
                .doesNotContain("pré-homologação");
        assertThat(ConsentDraftMarkStripper.apply(en, true))
                .startsWith("INFORMED CONSENT FORM\n")
                .doesNotContain("PREHOMOLOG")
                .doesNotContain("pre-homologation")
                .contains("Body.");
        assertThat(ConsentDraftMarkStripper.apply(es, true))
                .startsWith("FORMULARIO DE CONSENTIMIENTO INFORMADO\n")
                .doesNotContain("PREHOMOLOG")
                .doesNotContain("pre-homologación")
                .contains("Cuerpo.");
    }
}
