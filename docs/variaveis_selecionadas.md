# Variáveis selecionadas

Eu, Lara, mantive a solução no limite de 20 variáveis do questionário. O campo `V1032` é usado somente como peso técnico da pesquisa e não entra nessa contagem.

| # | Código | Pergunta ou campo | Pilar analítico |
|---:|---|---|---|
| 1 | `UF` | Unidade da Federação | Perfil territorial |
| 2 | `V1022` | Situação do domicílio | Perfil territorial |
| 3 | `A002` | Idade do morador | Perfil da população |
| 4 | `A003` | Sexo | Perfil da população |
| 5 | `A004` | Cor ou raça | Perfil da população |
| 6 | `B0011` | Teve febre | Sintomas clínicos |
| 7 | `B0012` | Teve tosse | Sintomas clínicos |
| 8 | `B0014` | Teve dificuldade para respirar | Sintomas clínicos |
| 9 | `B0019` | Teve fadiga | Sintomas clínicos |
| 10 | `B00111` | Teve perda de cheiro ou sabor | Sintomas clínicos |
| 11 | `B002` | Buscou estabelecimento de saúde por causa dos sintomas | Acesso à saúde |
| 12 | `B005` | Ficou internado por um dia ou mais | Acesso à saúde |
| 13 | `B008` | Fez teste para coronavírus | Comportamento e diagnóstico |
| 14 | `B011` | Grau de restrição de contato | Comportamento |
| 15 | `C001` | Trabalhou ou fez bico | Condição econômica |
| 16 | `C013` | Estava em trabalho remoto | Condição econômica |
| 17 | `D0051` | Recebeu auxílio emergencial relacionado ao coronavírus | Condição econômica |
| 18 | `D0053` | Valor de auxílio emergencial recebido | Condição econômica |
| 19 | `E001` | Domicílio solicitou empréstimo | Condição econômica |
| 20 | `F002A3` | Domicílio tinha máscaras | Proteção |

Eu derivarei `teve_algum_sintoma` quando houver resposta positiva em pelo menos um dos cinco sintomas. Eu mantenho ausente quando todas as cinco respostas estiverem ausentes. Também converto o nível 3 ou 4 de `B011` em `isolamento_intenso`.

Eu aplico o peso `V1032` somente nas proporções populacionais. Em perguntas domiciliares, eu apresento pessoas que residem em domicílios com a característica, para evitar interpretar registros repetidos como novas observações de domicílio.
