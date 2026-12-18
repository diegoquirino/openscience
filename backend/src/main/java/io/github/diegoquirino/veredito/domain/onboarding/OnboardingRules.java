package io.github.diegoquirino.veredito.domain.onboarding;

/** Which step is pending and who is eligible (research section 2); the only place these rules live. */
public final class OnboardingRules {

    private OnboardingRules() {}

    /**
     * The first step that holds: {@code ineligible}, {@code profile}, {@code not-open}, {@code consent},
     * {@code screening}, then {@code participation}. {@code ineligible} is checked first on purpose: a
     * participant who answered "no" always sees the same closing message. Name, skill and organization
     * come before the study-open / consent-form gate (specs 013 and 058), so the profile can be completed
     * while the study is still closed.
     *
     * @param currentFormId id of the current consent form, or {@code null} when there is none
     * @param name display name, or {@code null}/blank when the profile step is still pending
     * @param studyOpen whether the administrator has opened the study for TCLE and labeling
     */
    public static OnboardingStep stepOf(
            OnboardingState state, Long currentFormId, String name, boolean studyOpen) {
        if (state.screeningAnswer() == ScreeningAnswer.NO) {
            return OnboardingStep.INELIGIBLE;
        }
        if (name == null
                || name.isBlank()
                || state.professionalSkill() == null
                || state.organization() == null) {
            return OnboardingStep.PROFILE;
        }
        if (!studyOpen || currentFormId == null) {
            return OnboardingStep.NOT_OPEN;
        }
        if (!state.acceptedForm(currentFormId)) {
            return OnboardingStep.CONSENT;
        }
        if (state.screeningAnswer() == null) {
            return OnboardingStep.SCREENING;
        }
        return OnboardingStep.PARTICIPATION;
    }

    /**
     * Eligible only with the study open, name, skill, the current form accepted and a {@code yes_*}
     * screening answer.
     */
    public static boolean isEligible(
            OnboardingState state, Long currentFormId, String name, boolean studyOpen) {
        return stepOf(state, currentFormId, name, studyOpen) == OnboardingStep.PARTICIPATION
                && state.screeningAnswer() != null
                && state.screeningAnswer().eligible();
    }
}
