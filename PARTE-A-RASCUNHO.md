# Parte A — rascunho para revisão

**Tupla proposta:** São Bernardo do Campo × FitClub × P527. Confirme no Classroom se a tupla está disponível antes de adotá-la.

## A.1.a — CAP
A decisão é AP entre a pulseira (endpoint) e o roteador Wi-Fi (gateway). Quando o Wi-Fi cai, existe uma partição de comunicação entre esses dois componentes. A pulseira continua coletando e armazenando leituras localmente, priorizando disponibilidade em vez de interromper a coleta para exigir confirmação do gateway. Quando a conexão retorna, sincroniza os dados acumulados. A partição descrita é de conectividade endpoint–gateway, não uma partição entre réplicas de banco de dados.

## A.1.b — PACELC
Sob partição (P), a pulseira continua coletando e aceita consistência temporariamente eventual, sincronizando depois. Sem partição (E), a decisão prioriza baixa latência: publica a leitura sem aguardar confirmação de persistência remota para cada amostra. A consistência é recuperada pela sincronização e ordenação temporal usando `ts`; duplicatas devem ser tratadas por identificador idempotente.

## A.2.a — Matriz comparativa
| Critério | Buffer gerenciado (Firehose) | Log distribuído (Kinesis Streams) | Cluster Kafka (MSK) |
|---|---|---|---|
| Cobrança básica | Volume ingerido e recursos/opções de entrega | Shard-hours e volume de dados | Broker-hours, armazenamento e transferência |
| Retenção/replay | Buffer temporário; não é log durável para replay longo | Retenção configurável, leitura por shard/offset | Retenção configurável por tópico e offsets |
| Consumidor próprio? | Em geral não para entrega ao destino configurado | Sim, consumidores leem shards | Sim, consumidores/leitores de tópicos |
| Free Tier/local | Não presumir gratuidade; serviço AWS | Não presumir Free Tier; emulador local não equivale a serviço real | MSK não é Free Tier geral; Kafka pode rodar localmente |

## A.2.b — Escolha
Para a arquitetura-alvo da atividade, escolheríamos buffer gerenciado Firehose para descarregar JSON no object store com baixo esforço operacional. Ele simplifica a entrega e evita administrar consumidores e shards, mas não oferece o mesmo replay de um log distribuído. O histórico bruto no object store atende auditoria e reprocessamento de longo prazo. No protótipo entregue, a gravação é feita diretamente pelo consumidor MQTT, portanto Firehose ainda não está implementado.

## A.2.c — Quente/frio
A camada quente é DynamoDB, consultada por chave de paciente e com TTL de 24 horas para leituras recentes; alertas podem ter TTL de 30 dias. O histórico frio é JSON bruto particionado por ano/mês/dia/hora em object store, conservado pelo período de auditoria definido pela clínica. A passagem ocorre na ingestão: cada leitura é gravada na camada quente e também encaminhada ao armazenamento frio. Não unificar: NoSQL favorece baixa latência e acesso pontual, enquanto object store favorece baixo custo por volume e varreduras históricas.

## A.3 — FitClub (oferente proposto)
### A.3.a — Anonimização
A proposta do FitClub solicita BPM individual associado a nome para marketing e personal digital. Isso não é anonimização: o nome identifica diretamente a pessoa e a leitura de BPM é dado referente à saúde, portanto dado pessoal sensível. Mesmo retirar o nome e manter combinações como idade e CEP pode permitir reidentificação em grupos pequenos, conforme o problema de linkage demonstrado por Sweeney. Pelo art. 12, somente dado efetivamente anonimizado, sem reversão por meios próprios ou esforços razoáveis, sai do regime de dado pessoal. A simples substituição do nome por código é pseudonimização, não anonimização.

### A.3.b — § 4º ou § 5º
O § 5º do art. 11 é específico para operadoras de planos privados de assistência à saúde e seleção de risco; não é a regra diretamente aplicável ao FitClub, que é uma rede de academias. O ponto central é o art. 11, § 4º: a comunicação/compartilhamento de dados pessoais sensíveis de saúde entre controladores com objetivo de obter vantagem econômica é vedada, ressalvadas as hipóteses legais de prestação de serviços de saúde, assistência farmacêutica e assistência à saúde. O FitClub pretende receber BPM individual para marketing e personal digital, finalidade comercial que não se enquadra automaticamente nessas exceções. O compartilhamento, portanto, não deve ocorrer nessa forma. Consentimento genérico não deve ser tratado como solução automática para afastar a vedação específica; seria necessário reavaliar finalidade, base legal e desenho do serviço com orientação jurídica.

### A.3.c — Controlador × operador
Se o FitClub recebe os dados para definir sua própria finalidade de marketing e personal digital, passa a atuar como controlador autônomo, pois determina finalidade e meios essenciais do tratamento; não é mero operador da ClinSense. No Caminho B, uma medida técnica é manter os dados no MinIO com credenciais próprias de serviço, senha forte fora do repositório e portas limitadas a `127.0.0.1`, restringindo acesso ao bucket e evitando exposição pública. Em produção, isso exigiria política de acesso granular, criptografia, auditoria e contrato de tratamento adequado.
