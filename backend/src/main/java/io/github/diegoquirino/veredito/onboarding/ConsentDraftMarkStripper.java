package io.github.diegoquirino.veredito.onboarding;

/**
 * Removes known fixture/draft watermarks from a consent body when the administrator has marked
 * the TCLE as official (specs 048 and 060). Presentation-only: does not write to the database.
 */
public final class ConsentDraftMarkStripper {

    private ConsentDraftMarkStripper() {}

    /** Returns {@code text} unchanged when not official or blank; otherwise strips known draft marks. */
    public static String apply(String text, boolean consentOfficial) {
        if (!consentOfficial || text == null || text.isBlank()) {
            return text;
        }
        String out = text;
        out = out.replace(" - FIXTURE / RASCUNHO DEV - NÃO APROVADO PELO CEP", "");
        out = out.replace(" - FIXTURE / DEV DRAFT - NOT APPROVED BY THE CEP", "");
        out = out.replace(" - FIXTURE / BORRADOR DEV - NO APROBADO POR EL CEP", "");
        out = out.replace(" - PREHOMOLOG-1 / RASCUNHO PRÉ-HOMOLOGAÇÃO - NÃO APROVADO PELO CEP", "");
        out = out.replace(" - PREHOMOLOG-1 / PRE-HOMOLOGATION DRAFT - NOT APPROVED BY THE CEP", "");
        out = out.replace(" - PREHOMOLOG-1 / BORRADOR PRE-HOMOLOGACIÓN - NO APROBADO POR EL CEP", "");

        out = removeParagraph(
                out,
                "Este texto é rascunho para staging/dev-local, alinhado ao pacote CEP-TCLE. Não é o termo definitivo e não foi aprovado pelo Comitê de Ética em Pesquisa (CEP).");
        out = removeParagraph(
                out,
                "Este texto é rascunho para pré-homologação em produção, alinhado ao pacote CEP-TCLE. Não é o termo definitivo e não foi aprovado pelo Comitê de Ética em Pesquisa (CEP).");
        out = removeParagraph(
                out,
                "Marcação interna: rascunho para submissão CEP — NÃO APROVADO PELO CEP. Coleta com participantes reais somente após aprovação.");
        out = removeParagraph(
                out,
                "Marcação interna: pré-homologação produção — NÃO APROVADO PELO CEP. Coleta com participantes reais somente após aprovação.");

        out = out.replace(
                " This draft is for staging/dev-local only and was not approved by the research ethics committee (CEP). It mirrors the CEP-TCLE virtual-environment draft (Oficio Circular 02/2021, CNS 466/2012, LGPD).",
                "");
        out = out.replace(
                " This draft is for production pre-homologation only and was not approved by the research ethics committee (CEP). It mirrors the CEP-TCLE virtual-environment draft (Oficio Circular 02/2021, CNS 466/2012, LGPD).",
                "");
        out = out.replace(
                " Este borrador es solo para staging/dev-local y no fue aprobado por el comité de ética (CEP). Refleja el borrador CEP-TCLE de ambiente virtual (Oficio Circular 02/2021, CNS 466/2012, LGPD).",
                "");
        out = out.replace(
                " Este borrador es solo para pre-homologación en producción y no fue aprobado por el comité de ética (CEP). Refleja el borrador CEP-TCLE de ambiente virtual (Oficio Circular 02/2021, CNS 466/2012, LGPD).",
                "");

        out = out.replaceAll("\\n{3,}", "\n\n");
        return out.strip();
    }

    private static String removeParagraph(String text, String paragraph) {
        String withBreaks = paragraph + "\n\n";
        if (text.contains(withBreaks)) {
            return text.replace(withBreaks, "");
        }
        if (text.endsWith(paragraph)) {
            return text.substring(0, text.length() - paragraph.length()).stripTrailing();
        }
        return text.replace(paragraph, "");
    }
}
