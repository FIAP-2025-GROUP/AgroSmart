# Fase 4 — Validação (a executar pela equipe)

**Estado: nenhuma entrevista feita e nenhuma foto de campo medida.** Preencham com o que de fato ocorrer, inclusive o que contrariar o Canvas.

## 1. Entrevistas (meta: cerca de 5 agrônomos e 5 produtores)

Peçam consentimento e não registrem nomes nem contatos no repositório.

1. Conte a última vez em que viu um problema na folha. O que fez?
2. Quanto tempo levou até uma opinião técnica?
3. O que usa hoje para isso (conversa por mensagem, aplicativo, visita)?
4. (Agrônomo) Quantos produtores atende e o que consome seu tempo?
5. Mostrando o protótipo: o que falta para usar na próxima semana?
6. Pagaria? Quanto, e por qual unidade (laudo, mês, produtor)?

| Entrevista | Perfil | Problema ocorre? | Usa hoje | Pagaria / quanto | O que contrariou a hipótese |
|---|---|---|---|---|---|
| 1 | | | | | |

## 2. Hipóteses e critério (definam antes de entrevistar)

| Hipótese | Critério sugerido | Resultado |
|---|---|---|
| O agrônomo vê valor na triagem antes da visita | 3 de 5 dizem que usariam | |
| Aceita pagar por laudo revisado | 2 de 5 indicam um valor | |
| O produtor consegue tirar foto utilizável | 7 de 10 fotos sem aviso de qualidade | |

## 3. Fotos de campo

Criem `dados/campo/` com as fotos e um `gabarito.csv`:

```
arquivo;classe
foto_01.jpg;tomato_late_blight
foto_02.jpg;fora_do_catalogo
```

Depois rodem `.venv\Scripts\python.exe ferramentas\avaliar_campo.py`. O resultado vai para `docs/fase4/campo_metricas.json`.

O gabarito precisa vir de quem conhece a doença, não do próprio app. Poucas fotos não permitem conclusão estatística; digam quantas foram. As fotos não entram no Git (só o gabarito).

**Classificação mais precisa:** a Fase 4 pede isso e ainda **não está demonstrada**. A medida acima é a linha de base. Depois dela, retreinem com fotos de campo separadas das usadas no teste e comparem antes e depois.
