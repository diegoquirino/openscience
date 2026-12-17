-- Spec 047: ethics status, CEP contact fields, consent official flag; invite templates use placeholders.
ALTER TABLE config
    ADD COLUMN ethics_status VARCHAR(16) NOT NULL DEFAULT 'submitted' AFTER invite_reminder_at,
    ADD COLUMN ethics_committee VARCHAR(200) NOT NULL DEFAULT 'Comitê de Ética em Pesquisa do HUAC/UFCG' AFTER ethics_status,
    ADD COLUMN ethics_email VARCHAR(254) NOT NULL DEFAULT 'cep@huac.ufcg.edu.br' AFTER ethics_committee,
    ADD COLUMN ethics_email_alt VARCHAR(254) NULL AFTER ethics_email,
    ADD COLUMN ethics_phone VARCHAR(64) NOT NULL DEFAULT '(83) 2101-5545' AFTER ethics_email_alt,
    ADD COLUMN ethics_hours VARCHAR(200) NOT NULL DEFAULT 'de segunda a sexta, 8h–12h e 14h–17h' AFTER ethics_phone,
    ADD COLUMN consent_official BOOLEAN NOT NULL DEFAULT FALSE AFTER ethics_hours,
    ADD CONSTRAINT ck_config_ethics_status CHECK (ethics_status IN ('submitted', 'approved'));

UPDATE config
SET ethics_status = 'submitted',
    ethics_committee = 'Comitê de Ética em Pesquisa do HUAC/UFCG',
    ethics_email = 'cep@huac.ufcg.edu.br',
    ethics_email_alt = 'huaccep@gmail.com',
    ethics_phone = '(83) 2101-5545',
    ethics_hours = 'de segunda a sexta, 8h–12h e 14h–17h',
    consent_official = FALSE
WHERE id = 1;

UPDATE email_template
SET body = 'Olá, {{nome}}!

Meu nome é Carlos Diego Quirino Lima, sou doutorando do PPGCC/UFCG, e gostaria de convidar você a participar, de forma totalmente voluntária, de uma pesquisa online sobre manutenção de casos de teste a partir de mudanças em casos de uso.

A participação é pela plataforma Veredito: {{url}}

1. Você lê o Termo de Consentimento Livre e Esclarecido (TCLE) e decide se quer participar (pode recusar sem nenhum problema).
2. Se aceitar, entra com um código enviado ao seu e-mail, preenche um perfil rápido e responde a uma pergunta de triagem.
3. Se for elegível, classifica alguns itens (impacto da mudança e operação de manutenção sugerida). Dá para pausar ou sair a qualquer momento.

Não há entrevista nem gravação de áudio ou vídeo. Os dados são tratados sob pseudônimo nas análises e, nos agradecimentos de artigos e da tese, você escolhe se quer constar com seu primeiro e último nome ou permanecer anônimo(a).

A pesquisa {{ethics_status_phrase}} {{ethics_committee}} ({{caae}}). O TCLE na plataforma está {{tcle_status}}. Período de coleta: {{coleta_inicio}} a {{coleta_fim}}. Dúvidas sobre a pesquisa: responda este e-mail ou ligue (83) 98818-1876. Dúvidas sobre seus direitos como participante: {{ethics_committee}}, e-mail {{ethics_email}} (ou {{ethics_email_alt}}), telefone {{ethics_phone}}, {{ethics_hours}}.

Muito obrigado desde já! Sua experiência em engenharia de software e testes faz muita diferença para o estudo.

Um abraço,
Carlos Diego Quirino Lima
Doutorando – PPGCC/CEEI/UFCG
diegoquirino@gmail.com | (83) 98818-1876
Orientação: Prof. Dr. Wilkerson de Lucena Andrade | Coorientação: Prof. Dr. Everton Leandro Galdino Alves',
    updated_at = UTC_TIMESTAMP(6)
WHERE kind = 'inicial';

UPDATE email_template
SET body = 'Olá, {{nome}}!

Passando só para lembrar, com todo carinho e sem nenhuma pressão, do convite para a pesquisa online na plataforma Veredito:

{{url}}

Se já entrou e concluiu (ou decidiu não participar), pode desconsiderar este e-mail — está tudo certo.

Se ainda não teve tempo: o fluxo começa pelo Termo de Consentimento Livre e Esclarecido (TCLE) — você lê e só segue se quiser. Se aceitar, entra com um código enviado ao seu e-mail. A tarefa é objetiva, e você pode pausar ou sair quando preferir. A coleta vai até {{coleta_fim}}.

A pesquisa {{ethics_status_phrase}} {{ethics_committee}} ({{caae}}). O TCLE na plataforma está {{tcle_status}}. Dúvidas sobre a pesquisa: responda por aqui ou ligue (83) 98818-1876. Dúvidas sobre seus direitos como participante: {{ethics_committee}}, e-mail {{ethics_email}} (ou {{ethics_email_alt}}), telefone {{ethics_phone}}, {{ethics_hours}}.

Obrigado de novo pela atenção!

Um abraço,
Carlos Diego Quirino Lima
Doutorando – PPGCC/CEEI/UFCG
diegoquirino@gmail.com | (83) 98818-1876',
    updated_at = UTC_TIMESTAMP(6)
WHERE kind = 'lembrete';

UPDATE email_template
SET body = 'Olá, {{nome}}!

Só queria agradecer de coração pela sua participação na pesquisa na Veredito. Seu tempo e o cuidado ao rotular os itens fazem toda a diferença para o estudo (e para a tese).

Nos agradecimentos de artigos e da tese, vale a escolha que você fez na plataforma: se escolheu "sim", constarão seu primeiro e último nome; se escolheu "não", você permanece anônimo(a) e entra apenas na menção coletiva «Rotuladores Anonimizados por pedido [N]».

Seus dados de rotulagem seguem tratados sob pseudônimo e os resultados serão divulgados de forma agregada. Se quiser saber dos resultados gerais no futuro, é só me escrever: diegoquirino@gmail.com. Você também pode, a qualquer momento, retirar seu consentimento ou exercer seus direitos sobre seus dados (LGPD) pelo mesmo e-mail.

Dúvidas sobre seus direitos como participante: {{ethics_committee}} ({{caae}}), e-mail {{ethics_email}} (ou {{ethics_email_alt}}), telefone {{ethics_phone}}, {{ethics_hours}}.

Um abraço e obrigado de novo!

Carlos Diego Quirino Lima
Doutorando – PPGCC/CEEI/UFCG
diegoquirino@gmail.com | (83) 98818-1876',
    updated_at = UTC_TIMESTAMP(6)
WHERE kind = 'agradecimento';
