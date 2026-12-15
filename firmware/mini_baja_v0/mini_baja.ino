// Mini baja: controle pelo celular
// Placa: TTGO T7 V1.3 (na IDE, "ESP32 Dev Module")
// Requer o pacote "esp32 by Espressif Systems" versao 3.x
// Tracao: HW-039 (BTS7960). Direcao, dois tipos (escolha em DIRECAO_PASSO):
//   passo: motor NEMA23 SM1.8-D12-CS com o driver WD-2404 (PUL, DIR, ENA). Chaves: 8 micropassos.
//   Escap: motor DC Escap 28L28-416E com TB6612FNG e encoder (plano B do passo).
// Sensor frontal: VL53L3CX, biblioteca "STM32duino VL53L3CX"

#include <WiFi.h>
#include <WebServer.h>
#include <esp_timer.h>
#include <atomic>
#include <Wire.h>
#include <Preferences.h>
#include <driver/pulse_cnt.h>
#include <vl53lx_class.h>
#include "pagina.h"
#include "app.h"      // icones, manifesto e fontes da tela do celular

// ---------------- AJUSTES ----------------
const char *WIFI_NOME  = "MiniBaja";
const char *WIFI_SENHA = "troque-esta-senha";   // minimo de 8 caracteres

// false: so a tracao. true: liga a direcao.
const bool TEM_DIRECAO = true;
// Tipo da direcao. true: motor de passo + WD-2404. false: motor DC Escap + TB6612 + encoder.
// Com false, calibre ESCAP_CURSO antes (com 0 a direcao nao se move) ou deixe TEM_DIRECAO em false.
const bool DIRECAO_PASSO = true;

const int  FORCA_MAX   = 100;    // tracao, de 0 a 255. Comece baixo.
const bool INVERTE_TRACAO = true;    // true: o carro andava ao contrario, entao foi invertido

// Direcao com motor de passo. Posicoes em micropassos (1600 por volta do eixo).
const int  DIR_PASSOS_VOLTA = 1600;      // 8 micropassos x 200
const int  DIR_GRAUS_PADRAO = 35;        // do centro para cada lado. Muda na tela (botao Angulo)
const int  DIR_GRAUS_MIN = 5;
const int  DIR_GRAUS_MAX = 45;
const bool INVERTE_DIRECAO = false;      // troca o lado do controle na tela
const bool INVERTE_PASSO = false;        // true se o motor girar para o lado errado
const bool ENA_SOLTA_EM_HIGH = true;     // confirmado no teste: ENA em nivel baixo liga o motor, alto solta
const int  DIR_VEL_MAX = 1600;     // micropassos por segundo (1 volta por segundo)
const int  DIR_VEL_MIN = 150;      // velocidade perto do alvo
const int  DIR_ACEL = 8000;        // micropassos por segundo, a cada segundo
const int  DIR_TOLERANCIA = 2;     // perto assim do alvo ja para
// Teste do driver, sem usar o celular. 0: normal. 1: deixa o PUL+ em nivel alto fixo (meca 3,3 V
// entre PUL+ e PUL-). 2: gira o motor sozinho, devagar. Volte para 0 depois.
const int  TESTE_DRIVER = 0;
// Escap com TB6612 e encoder (so com DIRECAO_PASSO = false). Posicoes em contagens do encoder (8192 por volta).
const int  ESCAP_CURSO = 0;              // do centro para cada lado. CALIBRE com o Monitor Serial
const bool ESCAP_INVERTE_MOTOR = false;  // use se der falha assim que o motor mexer
const bool ESCAP_INVERTE_ENCODER = false;
const int  ESCAP_FORCA_MAX = 90;         // de 0 a 255. Comece baixo: o motor e de 24 V
const int  ESCAP_FORCA_MIN = 55;
const int  ESCAP_TOLERANCIA = 40;
const int  ESCAP_FAIXA_FREIO = 600;
const int  ESCAP_MOV_MINIMO = 25;        // precisa andar isto a cada janela, senao falha
const uint32_t ESCAP_JANELA_MS = 300;
const uint32_t ESCAP_PAUSA_MS = 30;
const bool MOSTRA_POSICAO = true;  // mostra no Monitor Serial a posicao (use para calibrar o curso)

// Sensor frontal. Com true, sem leitura do sensor o carro NAO anda para frente.
const bool TEM_SENSOR = true;
const int  DIST_BLOQUEIO_MM = 400;   // abaixo disso bloqueia a frente
const int  DIST_ALERTA_MM = 1200;    // abaixo disso comeca a apitar
const int  FOLGA_LIBERA_MM = 100;    // precisa afastar isso a mais para liberar

// Bateria de chumbo 12 V medida pelo INA219, no mesmo I2C do sensor frontal.
// O INA219 fica no ramal do LM2596, depois do botao. Nunca no fio dos motores.
const bool TEM_INA219 = true;
const uint8_t INA219_ENDERECO = 0x40;
const float INA219_SHUNT_OHM = 0.1;      // resistor "R100" da placa
const float BAT_AJUSTE = 1.000;          // compare com o multimetro e corrija aqui
const bool BAT_AGM = false;              // true se a bateria for selada (AGM, "MF")
const float BAT_FRACA_V = 10.5;          // abaixo disso, mesmo andando, a bateria esta no fim
const float BAT_CARREGANDO_V = 13.2;     // acima disso, esta no carregador
const uint32_t BAT_REPOUSO_MS = 5000;    // motores parados ha este tempo: a carga e confiavel

// false: buzzer ativo (apita so com energia). true: buzzer passivo (precisa de tom).
const bool BUZZER_PASSIVO = false;
const int  BUZZER_LIGADO = HIGH;     // so para o ativo. Alguns modulos usam LOW
const bool BIPE_RE = true;           // apita enquanto anda de re
const uint32_t BIPE_RE_MS = 500;     // tempo apitando e tempo em silencio

// Fitas WS2812 na frente: duas barras em sequencia (DOUT da primeira no DIN da segunda).
// Piscam junto com os piscas traseiros e ficam apagadas no resto do tempo.
const bool TEM_FITA = true;
const int  FITA_LEDS_BARRA = 8;          // LEDs em cada barra
const bool FITA_ESQ_PRIMEIRO = true;     // false se a barra ligada na ESP for a da direita
const uint8_t FITA_R = 255, FITA_G = 170, FITA_B = 0;  // cor do pisca (ambar amarelado). Mais verde = mais amarelo
const uint8_t FITA_BRILHO = 160;         // de 0 a 255. Mais alto gasta mais
// Pisca correndo: os LEDs acendem em sequencia, de dentro para fora.
const bool FITA_CORRENDO = true;         // false: acende a barra inteira de uma vez
const bool FITA_CORRE_PARA_FORA = true;  // false: corre de fora para dentro
const uint32_t FITA_TEMPO_CORRIDA_MS = 300;   // tempo para acender a barra toda (menor que TEMPO_PISCA_MS)
// Em que sentido o numero do LED cresce em cada barra. Se correr ao contrario, troque.
const bool FITA_ESQ_CRESCE_PARA_FORA = false;   // barra esquerda: o 1o LED fica no lado de fora?
const bool FITA_DIR_CRESCE_PARA_FORA = true;

static_assert(DIR_GRAUS_MIN <= DIR_GRAUS_MAX && DIR_VEL_MIN <= DIR_VEL_MAX && DIR_VEL_MAX < 10000, "confira os ajustes da direcao");

// ---------------- PINOS ----------------
const int PINO_RPWM = 25;
const int PINO_LPWM = 26;
const int PINO_EN_TRACAO = 27;   // resistor de 10k para GND
// Driver WD-2404: PUL+, DIR+ e ENA+ nos pinos. PUL-, DIR- e ENA- no GND.
const int PINO_PUL = 32;
const int PINO_DIR = 33;
const int PINO_ENA = 23;         // opcional. Sem o fio, o motor fica sempre travado
// Escap + TB6612FNG (so com DIRECAO_PASSO = false). Usa os mesmos pinos 32, 33 e 23 do driver de passo.
const int PINO_DIR_PWM = 32;     // PWMA
const int PINO_DIR_IN1 = 33;     // AIN1
const int PINO_DIR_IN2 = 23;     // AIN2
const int PINO_DIR_STBY = 19;    // STBY, com resistor de 10k para GND
const int PINO_ENC_A = 34;       // sem resistor interno: 10k para 3V3
const int PINO_ENC_B = 35;       // sem resistor interno: 10k para 3V3
const int PINO_PISCA_ESQ = 18;   // TRIG/PWM do modulo D4184 esquerdo
const int PINO_PISCA_DIR = 21;   // TRIG/PWM do modulo D4184 direito
const int PINO_FAROL = 17;       // TRIG/PWM do modulo D4184 dos dois farois
const int PINO_LUZ_RE = 2;       // TRIG/PWM do modulo D4184 da luz de re
const int PINO_FITA = 5;         // DIN da primeira barra WS2812, com resistor de 330 ohm

const int PINO_SDA = 13;         // marcado TCK na placa
const int PINO_SCL = 14;         // marcado TMS na placa
const int PINO_XSHUT = 4;
const int PINO_BUZZER = 22;

const uint32_t TEMPO_SEM_LEITURA_MS = 400;
const uint32_t TEMPO_SEM_SINAL_MS = 500;
const uint32_t CICLO_US = 4000;
const int RAMPA = 1;             // quanto a forca sobe por ciclo
const uint32_t TEMPO_PISCA_MS = 400;  // tempo aceso e tempo apagado
// O farol de moto troca de modo quando a energia corta e volta.
// O botao Modo apaga o farol por este tempo. Se nao trocar, aumente; se desligar, diminua.
const uint32_t FAROL_PULSO_MS = 300;

// ---------------- ESTADO ----------------
enum Direcao { SEM_REFERENCIA, BUSCANDO, CENTRALIZANDO, PRONTA, FALHA };

// Escritos pela pagina e lidos pelo ciclo de controle
std::atomic<bool> ligado(false);
std::atomic<int> pedidoTracao(0);    // -100 a 100
std::atomic<int> pedidoDirecao(0);   // -100 a 100
std::atomic<uint32_t> ultimoSinal(0);
std::atomic<bool> pedidoCentralizar(false);
std::atomic<bool> recebeuComando(false);
std::atomic<bool> piscaEsq(false);
std::atomic<bool> piscaDir(false);
std::atomic<bool> farol(false);
std::atomic<uint32_t> farolApagadoAte(0);   // pulso do botao Modo

// Escritos pela leitura do sensor
std::atomic<int> distanciaMm(-1);          // -1 = nada no alcance
std::atomic<bool> obstaculo(false);
std::atomic<bool> temLeitura(false);
std::atomic<uint32_t> momentoLeitura(0);
std::atomic<bool> travaFrente(false);      // exige soltar o acelerador

// Escritos pela leitura da bateria
std::atomic<int> batMv(-1);          // tensao filtrada em mV, -1 = sem INA219
std::atomic<int> batPct(-1);         // carga estimada em repouso, -1 = ainda sem estimativa
std::atomic<int> batSituacao(0);     // 0 normal, 1 fraca, 2 carregando
std::atomic<uint32_t> ultimoMovimento(0);   // escrito pelos motores

// Alterados somente pelo ciclo de controle
std::atomic<int> estadoDirecao(SEM_REFERENCIA);
std::atomic<int> cursoGraus(DIR_GRAUS_PADRAO);   // vale ate o fim; fica salvo na memoria da ESP
Preferences memoria;
std::atomic<int> zeroDirecao(0);   // posicao (em passos) que corresponde as rodas retas
int forcaAtual = 0;        // -255 a 255
bool aceleradorSolto = false;

// Motor de passo: o temporizador gera os pulsos, o ciclo de controle so escolhe a velocidade
volatile int32_t posicaoPassos = 0;      // micropassos desde que a ESP ligou
volatile int32_t velocidadeAlvo = 0;     // passos por segundo, com sinal
volatile int32_t velocidadeAtual = 0;
volatile bool pulsoAlto = false;
volatile bool sentidoFrente = true;
hw_timer_t *timerPasso = nullptr;

uint32_t chaveSessao = 0;
WebServer servidor(80);
VL53LX sensor(&Wire, PINO_XSHUT);

// ---------------- SENSOR FRONTAL ----------------
// mm = distancia do objeto mais proximo, ou -1 se nao ha objeto
void registraLeitura(int mm) {
  static int livres = 0;
  distanciaMm = mm;
  if (mm >= 0 && mm <= DIST_BLOQUEIO_MM) {
    obstaculo = true;           // uma leitura perto ja bloqueia
    livres = 0;
  } else if (mm < 0 || mm > DIST_BLOQUEIO_MM + FOLGA_LIBERA_MM) {
    if (++livres >= 3) {        // para liberar, tres leituras seguidas
      obstaculo = false;
      livres = 3;
    }
  } else {
    livres = 0;
  }
  momentoLeitura = millis();
  temLeitura = true;
}

bool sensorSemLeitura() {
  // a ordem importa: primeiro le o momento, depois o relogio
  uint32_t momento = momentoLeitura.load();
  return !temLeitura || millis() - momento > TEMPO_SEM_LEITURA_MS;
}

void interpretaMedida(const VL53LX_MultiRangingData_t &dados) {
  int perto = -1;
  bool duvida = false;
  for (int j = 0; j < dados.NumberOfObjectsFound; j++) {
    int st = dados.RangeData[j].RangeStatus;
    int mm = max((int)dados.RangeData[j].RangeMilliMeter, 0);
    // 0 valida, 3 muito perto, 6 sem checagem de alcance, 11 pulsos unidos
    if (st == 0 || st == 3 || st == 6 || st == 11) {
      if (perto < 0 || mm < perto) perto = mm;
    } else if (st != 4 && st != 255) {
      duvida = true;
    }
  }
  // leitura duvidosa nao conta: se persistir, a frente e bloqueada
  if (perto >= 0 || !duvida) registraLeitura(perto);
}

bool iniciaSensor() {
  sensor.VL53LX_Off();
  delay(10);
  if (sensor.InitSensor(0x52) != 0) return false;
  if (sensor.VL53LX_SetMeasurementTimingBudgetMicroSeconds(33000) != 0) return false;
  return sensor.VL53LX_StartMeasurement() == 0;
}

// ---------------- BATERIA (INA219) ----------------
bool leRegistroIna(uint8_t reg, uint16_t &valor) {
  Wire.beginTransmission(INA219_ENDERECO);
  Wire.write(reg);
  if (Wire.endTransmission() != 0) return false;
  if (Wire.requestFrom(INA219_ENDERECO, (uint8_t)2) != 2) return false;
  valor = (uint16_t)Wire.read() << 8;
  valor |= Wire.read();
  return true;
}

// carga de uma bateria de chumbo parada (sem motor puxando), a 25 graus
int cargaPelaTensao(float v) {
  static const float comum[5][2] = {{11.90, 0}, {12.06, 25}, {12.24, 50}, {12.45, 75}, {12.65, 100}};
  static const float agm[5][2] = {{11.80, 0}, {12.00, 25}, {12.30, 50}, {12.60, 75}, {12.85, 100}};
  const float (*t)[2] = BAT_AGM ? agm : comum;
  if (v <= t[0][0]) return 0;
  for (int i = 1; i < 5; i++) {
    if (v <= t[i][0]) {
      float f = (v - t[i - 1][0]) / (t[i][0] - t[i - 1][0]);
      return (int)(t[i - 1][1] + f * (t[i][1] - t[i - 1][1]) + 0.5f);
    }
  }
  return 100;
}

void leBateria() {
  static uint32_t ultima = 0, ultimoAviso = 0, abaixo = 0;
  static int falhas = 0;
  static float filtrada = -1;
  if (millis() - ultima < 250) return;
  ultima = millis();

  uint16_t barramento, shunt;
  if (!leRegistroIna(0x02, barramento) || !leRegistroIna(0x01, shunt)) {
    if (++falhas == 8) {
      batMv = -1;
      batPct = -1;
      filtrada = -1;
      Serial.println("INA219 nao respondeu. Confira as ligacoes.");
    }
    return;
  }
  falhas = 0;
  float corrente = (int16_t)shunt * 0.00001f / INA219_SHUNT_OHM;   // A
  // o INA219 mede depois do resistor: soma a queda para ter a tensao da bateria
  float v = ((barramento >> 3) * 0.004f + (int16_t)shunt * 0.00001f) * BAT_AJUSTE;
  filtrada = filtrada < 0 ? v : filtrada + 0.2f * (v - filtrada);
  batMv = (int)(filtrada * 1000);

  uint32_t mov = ultimoMovimento.load();
  bool repouso = millis() - mov > BAT_REPOUSO_MS;
  if (filtrada >= BAT_CARREGANDO_V) {
    batSituacao = 2;
    batPct = 100;
  } else {
    // fraca: abaixo do limite por 2 s seguidos, mesmo com o motor puxando
    if (filtrada >= BAT_FRACA_V) abaixo = millis();
    bool fraca = millis() - abaixo > 2000;
    if (repouso) batPct = cargaPelaTensao(filtrada);
    batSituacao = fraca || (batPct >= 0 && batPct <= 20) ? 1 : 0;
  }

  if (millis() - ultimoAviso > 10000) {
    ultimoAviso = millis();
    Serial.printf("Bateria: %.2f V  carga %d%%  eletronica %.0f mA%s\n", filtrada, batPct.load(),
                  corrente * 1000, repouso ? "" : "  (motor em uso)");
  }
}

// ---------------- TAREFA DO I2C ----------------
// Sensor frontal e INA219 no mesmo barramento: so esta tarefa usa o I2C.
// Roda separada para nao atrasar os motores nem a pagina.
void tarefaI2C(void *) {
  Wire.setBufferSize(256);
  Wire.begin(PINO_SDA, PINO_SCL, 400000);
  if (TEM_SENSOR) sensor.begin();
  bool sensorOk = false;
  uint32_t ultimoDado = 0, ultimaTentativa = 0;
  bool primeira = true;
  while (true) {
    if (TEM_SENSOR && !sensorOk && (primeira || millis() - ultimaTentativa >= 2000)) {
      primeira = false;
      ultimaTentativa = millis();
      sensorOk = iniciaSensor();
      if (sensorOk) ultimoDado = millis();
      else Serial.println("Sensor nao respondeu. Confira as ligacoes.");
    }
    if (sensorOk) {
      uint8_t pronto = 0;
      if (sensor.VL53LX_GetMeasurementDataReady(&pronto) == 0 && pronto) {
        VL53LX_MultiRangingData_t dados;
        if (sensor.VL53LX_GetMultiRangingData(&dados) == 0) {
          interpretaMedida(dados);
          ultimoDado = millis();
        }
        sensor.VL53LX_ClearInterruptAndStartMeasurement();
      }
      if (millis() - ultimoDado >= 1000) {
        Serial.println("Sensor parou de medir. Reiniciando.");
        sensorOk = false;
        primeira = true;
      }
    }
    if (TEM_INA219) leBateria();
    delay(5);
  }
}

// ---------------- BIPE ----------------
void buzzer(bool som) {
  static int anterior = -1;
  if (anterior == (int)som) return;
  anterior = som;
  if (BUZZER_PASSIVO) ledcWriteTone(PINO_BUZZER, som ? 2500 : 0);
  else digitalWrite(PINO_BUZZER, som ? BUZZER_LIGADO : !BUZZER_LIGADO);
}

// apita so com o carro ligado: de re, bipe de caminhao; para frente, quanto mais perto, mais rapido
void atualizaBipe() {
  static uint32_t inicioRe = 0;
  static bool deRe = false;
  bool re = BIPE_RE && ligado && forcaAtual < 0;
  if (re && !deRe) inicioRe = millis();   // o primeiro bipe sai na hora
  deRe = re;
  digitalWrite(PINO_LUZ_RE, ligado && forcaAtual < 0);   // a luz acende mesmo com BIPE_RE = false
  bool som = false;
  if (re) {
    som = (millis() - inicioRe) % (2 * BIPE_RE_MS) < BIPE_RE_MS;   // o sensor olha so para a frente
  } else if (TEM_SENSOR && ligado && !sensorSemLeitura()) {
    int mm = distanciaMm;
    if (obstaculo) {
      som = true;                          // continuo
    } else if (mm >= 0 && mm <= DIST_ALERTA_MM) {
      uint32_t periodo = 150 + (uint32_t)max(mm - DIST_BLOQUEIO_MM, 0) * 550 /
                               (DIST_ALERTA_MM - DIST_BLOQUEIO_MM);
      som = millis() % periodo < 70;
    }
  }
  buzzer(som);
}

// ---------------- MOTORES ----------------
void aplicaTracao(int forca) {
  if (forca != 0) ultimoMovimento = millis();
  int f = INVERTE_TRACAO ? -forca : forca;
  // zera primeiro o lado que nao vai ser usado
  if (f >= 0) {
    ledcWrite(PINO_LPWM, 0);
    ledcWrite(PINO_RPWM, f);
  } else {
    ledcWrite(PINO_RPWM, 0);
    ledcWrite(PINO_LPWM, -f);
  }
}

// ---------------- MOTOR DE PASSO DA DIRECAO ----------------
const int PASSO_TICK_HZ = 20000;   // o temporizador roda a cada 50 us

// Roda a 20 kHz. Sem float aqui dentro.
void IRAM_ATTR passoISR() {
  static uint32_t tickRampa = 0, acumulado = 0;
  if (pulsoAlto) {
    digitalWrite(PINO_PUL, LOW);
    pulsoAlto = false;
  }
  if (++tickRampa >= PASSO_TICK_HZ / 1000) {      // a cada 1 ms ajusta a velocidade
    tickRampa = 0;
    int32_t alvo = velocidadeAlvo, v = velocidadeAtual;
    int32_t degrau = DIR_ACEL / 1000;
    if (v < alvo) v = (alvo - v < degrau) ? alvo : v + degrau;
    else if (v > alvo) v = (v - alvo < degrau) ? alvo : v - degrau;
    velocidadeAtual = v;
  }
  int32_t v = velocidadeAtual;
  if (v == 0) {
    acumulado = 0;
    return;
  }
  bool frente = v > 0;
  if (frente != sentidoFrente) {                   // muda o sentido e da um tempo ao driver
    sentidoFrente = frente;
    digitalWrite(PINO_DIR, (frente != INVERTE_PASSO) ? HIGH : LOW);
    return;
  }
  acumulado += (uint32_t)(frente ? v : -v);
  if (acumulado >= (uint32_t)PASSO_TICK_HZ) {
    acumulado -= PASSO_TICK_HZ;
    digitalWrite(PINO_PUL, HIGH);
    pulsoAlto = true;
    posicaoPassos = posicaoPassos + (frente ? 1 : -1);
  }
}

void enaMotor(bool ativo) {   // ativo: motor travado e pronto para girar
  digitalWrite(PINO_ENA, ativo == ENA_SOLTA_EM_HIGH ? LOW : HIGH);
}

bool iniciaPasso() {
  timerPasso = timerBegin(PASSO_TICK_HZ);
  if (!timerPasso) return false;
  timerAttachInterrupt(timerPasso, &passoISR);
  timerAlarm(timerPasso, 1, true, 0);
  return true;
}

void paraPasso() {
  if (TESTE_DRIVER == 2) return;
  velocidadeAlvo = 0;
}

// leva a direcao ate o alvo (em passos a partir do centro). Devolve true quando chegou.
bool levaPasso(int alvo, int posicao) {
  int erro = alvo - (posicao - zeroDirecao);
  if (abs(erro) <= DIR_TOLERANCIA) {
    velocidadeAlvo = 0;
    return true;
  }
  // perfil com freada: a velocidade cai com a raiz da distancia que falta
  float v = sqrtf(1.4f * DIR_ACEL * abs(erro));
  int vel = constrain((int)v, DIR_VEL_MIN, DIR_VEL_MAX);
  velocidadeAlvo = erro > 0 ? vel : -vel;
  return false;
}

void controlaPasso() {
  int posicao = posicaoPassos;
  bool pediu = pedidoCentralizar.exchange(false);
  if (velocidadeAtual != 0) ultimoMovimento = millis();
  switch (estadoDirecao.load()) {
    case SEM_REFERENCIA:
      paraPasso();
      if (pediu) {
        zeroDirecao = posicao;          // as rodas estao retas agora
        estadoDirecao = PRONTA;
      }
      break;

    case PRONTA: {
      int comando = INVERTE_DIRECAO ? -pedidoDirecao.load() : pedidoDirecao.load();
      long cursoPassos = (long)cursoGraus.load() * DIR_PASSOS_VOLTA / 360;
      levaPasso(comando * cursoPassos / 100, posicao);
      break;
    }

    default:
      estadoDirecao = SEM_REFERENCIA;
      break;
  }
}

// ---------------- DIRECAO COM MOTOR DC (ESCAP + TB6612 + ENCODER) ----------------
pcnt_unit_handle_t contadorEnc = nullptr;
bool encoderOk = false;
int sentidoEscap = 0, ultimoSentidoEscap = 0;
uint32_t momentoParadaEscap = 0, inicioJanelaEscap = 0;
int posicaoJanelaEscap = 0;

// usa o contador de pulsos do proprio ESP32: nao perde pulso com o Wi-Fi ocupado
bool iniciaEncoder() {
  pcnt_unit_config_t unidade = {};
  unidade.low_limit = -30000;
  unidade.high_limit = 30000;
  unidade.flags.accum_count = 1;        // soma as voltas do contador
  if (pcnt_new_unit(&unidade, &contadorEnc) != ESP_OK) return false;

  pcnt_glitch_filter_config_t filtro = {};
  filtro.max_glitch_ns = 1000;          // ignora ruido muito curto
  if (pcnt_unit_set_glitch_filter(contadorEnc, &filtro) != ESP_OK) return false;

  pcnt_chan_config_t cfgA = {};
  cfgA.edge_gpio_num = PINO_ENC_A;
  cfgA.level_gpio_num = PINO_ENC_B;
  pcnt_chan_config_t cfgB = {};
  cfgB.edge_gpio_num = PINO_ENC_B;
  cfgB.level_gpio_num = PINO_ENC_A;
  pcnt_channel_handle_t canalA, canalB;
  if (pcnt_new_channel(contadorEnc, &cfgA, &canalA) != ESP_OK) return false;
  if (pcnt_new_channel(contadorEnc, &cfgB, &canalB) != ESP_OK) return false;
  pcnt_channel_set_edge_action(canalA, PCNT_CHANNEL_EDGE_ACTION_DECREASE, PCNT_CHANNEL_EDGE_ACTION_INCREASE);
  pcnt_channel_set_level_action(canalA, PCNT_CHANNEL_LEVEL_ACTION_KEEP, PCNT_CHANNEL_LEVEL_ACTION_INVERSE);
  pcnt_channel_set_edge_action(canalB, PCNT_CHANNEL_EDGE_ACTION_INCREASE, PCNT_CHANNEL_EDGE_ACTION_DECREASE);
  pcnt_channel_set_level_action(canalB, PCNT_CHANNEL_LEVEL_ACTION_KEEP, PCNT_CHANNEL_LEVEL_ACTION_INVERSE);

  pcnt_unit_add_watch_point(contadorEnc, unidade.high_limit);
  pcnt_unit_add_watch_point(contadorEnc, unidade.low_limit);
  return pcnt_unit_enable(contadorEnc) == ESP_OK &&
         pcnt_unit_clear_count(contadorEnc) == ESP_OK &&
         pcnt_unit_start(contadorEnc) == ESP_OK;
}

int leEncoder() {
  int contagem = 0;
  if (encoderOk) pcnt_unit_get_count(contadorEnc, &contagem);
  return ESCAP_INVERTE_ENCODER ? -contagem : contagem;
}

void motorEscap(int forca) {
  if (forca == 0) {                     // IN1 e IN2 em HIGH: freia
    ledcWrite(PINO_DIR_PWM, 0);
    digitalWrite(PINO_DIR_IN1, HIGH);
    digitalWrite(PINO_DIR_IN2, HIGH);
    return;
  }
  ultimoMovimento = millis();
  int f = ESCAP_INVERTE_MOTOR ? -forca : forca;
  digitalWrite(PINO_DIR_IN1, f > 0 ? HIGH : LOW);
  digitalWrite(PINO_DIR_IN2, f > 0 ? LOW : HIGH);
  ledcWrite(PINO_DIR_PWM, abs(f));
}

void paraEscap() {
  if (sentidoEscap != 0) momentoParadaEscap = millis();
  sentidoEscap = 0;
  motorEscap(0);
}

void falhaEscap(const char *motivo) {
  paraEscap();
  digitalWrite(PINO_DIR_STBY, LOW);
  estadoDirecao = FALHA;
  Serial.print("Falha na direcao: ");
  Serial.println(motivo);
}

// aciona o motor num sentido e confere se o encoder responde para o mesmo lado
bool andaEscap(int sentido, int forca, int contagem) {
  if (sentido != sentidoEscap) {
    if (sentidoEscap != 0) paraEscap();
    // para inverter, espera o motor parar
    if (ultimoSentidoEscap != 0 && sentido != ultimoSentidoEscap && millis() - momentoParadaEscap < ESCAP_PAUSA_MS) return true;
    sentidoEscap = ultimoSentidoEscap = sentido;
    inicioJanelaEscap = millis();
    posicaoJanelaEscap = contagem;
  } else if (millis() - inicioJanelaEscap >= ESCAP_JANELA_MS) {
    if ((contagem - posicaoJanelaEscap) * sentido < ESCAP_MOV_MINIMO) {
      falhaEscap("nao andou para o lado certo (motor travado, invertido ou encoder solto)");
      return false;
    }
    inicioJanelaEscap = millis();
    posicaoJanelaEscap = contagem;
  }
  motorEscap(sentido * forca);
  return true;
}

// devolve true quando chegou no alvo
bool levaEscap(int alvo, int contagem) {
  int erro = alvo - (contagem - zeroDirecao);
  // depois de parado, so volta a mexer com um erro um pouco maior
  int folga = sentidoEscap == 0 ? ESCAP_TOLERANCIA * 3 / 2 : ESCAP_TOLERANCIA;
  if (abs(erro) <= folga) {
    paraEscap();
    return true;
  }
  int forca = ESCAP_FORCA_MIN + (long)(ESCAP_FORCA_MAX - ESCAP_FORCA_MIN) * min(abs(erro), ESCAP_FAIXA_FREIO) / ESCAP_FAIXA_FREIO;
  andaEscap(erro > 0 ? 1 : -1, forca, contagem);
  return false;
}

void controlaEscap() {
  int contagem = leEncoder();
  bool pediu = pedidoCentralizar.exchange(false);
  if (!encoderOk) {
    if (estadoDirecao != FALHA) falhaEscap("contador do encoder nao iniciou");
    return;
  }
  switch (estadoDirecao.load()) {
    case SEM_REFERENCIA:
      paraEscap();
      if (pediu) {
        zeroDirecao = contagem;         // as rodas estao retas agora
        estadoDirecao = PRONTA;
      }
      break;

    case PRONTA: {
      // muito longe do curso: o zero esta errado
      if (ESCAP_CURSO > 0 && abs(contagem - zeroDirecao) > ESCAP_CURSO + ESCAP_CURSO / 2 + 500) {
        falhaEscap("posicao muito alem do curso");
        break;
      }
      int comando = INVERTE_DIRECAO ? -pedidoDirecao.load() : pedidoDirecao.load();
      levaEscap((long)comando * ESCAP_CURSO / 100, contagem);
      break;
    }

    default:  // FALHA: so sai apertando Parar e ligando de novo
      break;
  }
}

// ---------------- ESCOLHA DA DIRECAO ----------------
void paraDirecao() {
  if (DIRECAO_PASSO) paraPasso();
  else paraEscap();
}

void ligaDirecao() {
  if (DIRECAO_PASSO) enaMotor(true);
  else if (estadoDirecao != FALHA) digitalWrite(PINO_DIR_STBY, HIGH);
}

void controlaDirecao() {
  if (DIRECAO_PASSO) controlaPasso();
  else controlaEscap();
}

void desligaTudo() {
  forcaAtual = 0;
  aplicaTracao(0);
  digitalWrite(PINO_EN_TRACAO, LOW);
  paraDirecao();
  if (DIRECAO_PASSO) {
    if (TESTE_DRIVER == 0) enaMotor(false);   // solta o motor: o zero se perde, e preciso centralizar de novo
    estadoDirecao = SEM_REFERENCIA;
  } else {
    digitalWrite(PINO_DIR_STBY, LOW);
    // o encoder continua contando com o motor desligado, entao o zero vale ate
    // a ESP reiniciar. So se perde numa falha ou no meio da centralizacao.
    if (estadoDirecao != PRONTA) estadoDirecao = SEM_REFERENCIA;
  }
  pedidoCentralizar = false;
  aceleradorSolto = false;
  travaFrente = false;
}

// ---------------- FITAS DA FRENTE ----------------
const int FITA_LEDS = 2 * FITA_LEDS_BARRA;
rmt_data_t fitaBits[FITA_LEDS * 24];
bool fitaOk = false;

// monta os bits de todos os LEDs (ordem verde, vermelho, azul) e devolve quantos sao.
// nEsq e nDir: quantos LEDs de cada barra ficam acesos, contando de dentro para fora
int montaFita(int nEsq, int nDir) {
  uint8_t r = FITA_R * FITA_BRILHO / 255, g = FITA_G * FITA_BRILHO / 255, b = FITA_B * FITA_BRILHO / 255;
  int i = 0;
  for (int led = 0; led < FITA_LEDS; led++) {
    bool primeira = led < FITA_LEDS_BARRA;
    bool ehEsq = (primeira == FITA_ESQ_PRIMEIRO);
    int k = led % FITA_LEDS_BARRA;
    bool cresceFora = ehEsq ? FITA_ESQ_CRESCE_PARA_FORA : FITA_DIR_CRESCE_PARA_FORA;
    int dist = cresceFora ? k : FITA_LEDS_BARRA - 1 - k;          // 0 = mais perto do centro
    int ordem = FITA_CORRE_PARA_FORA ? dist : FITA_LEDS_BARRA - 1 - dist;
    bool aceso = ordem < (ehEsq ? nEsq : nDir);
    uint8_t cor[3] = {aceso ? g : (uint8_t)0, aceso ? r : (uint8_t)0, aceso ? b : (uint8_t)0};
    for (int c = 0; c < 3; c++) {
      for (int bit = 7; bit >= 0; bit--) {
        bool um = (cor[c] >> bit) & 1;
        fitaBits[i].level0 = 1;                  // 1 tick = 0,1 us
        fitaBits[i].duration0 = um ? 8 : 4;
        fitaBits[i].level1 = 0;
        fitaBits[i].duration1 = um ? 4 : 8;
        i++;
      }
    }
  }
  return i;
}

// so envia quando muda, e sem esperar o fim do envio
void atualizaFita(int nEsq, int nDir) {
  static int anterior = 0;               // o setup ja deixa tudo apagado
  int estado = nEsq * 32 + nDir;
  if (!fitaOk || estado == anterior) return;
  if (!rmtTransmitCompleted(PINO_FITA)) return;   // ainda enviando: tenta no proximo ciclo
  if (rmtWriteAsync(PINO_FITA, fitaBits, montaFita(nEsq, nDir))) anterior = estado;
}

// ---------------- PISCA ----------------
void atualizaPiscas() {
  static bool piscando = false;
  static uint32_t inicio = 0;
  bool esq = piscaEsq, dir = piscaDir;
  if (!esq && !dir) {
    piscando = false;
  } else if (!piscando) {
    piscando = true;
    inicio = millis();          // comeca aceso
  }
  bool aceso = piscando && ((millis() - inicio) / TEMPO_PISCA_MS) % 2 == 0;
  digitalWrite(PINO_PISCA_ESQ, esq && aceso);
  digitalWrite(PINO_PISCA_DIR, dir && aceso);
  // fita: acende LED por LED durante o tempo aceso, depois apaga tudo
  int n = 0;
  if (aceso) {
    uint32_t t = (millis() - inicio) % (2 * TEMPO_PISCA_MS);
    n = FITA_CORRENDO ? min((int)(t * FITA_LEDS_BARRA / FITA_TEMPO_CORRIDA_MS) + 1, FITA_LEDS_BARRA) : FITA_LEDS_BARRA;
  }
  atualizaFita(esq ? n : 0, dir ? n : 0);
  bool pulso = (int32_t)(farolApagadoAte.load() - millis()) > 0;
  digitalWrite(PINO_FAROL, farol && !pulso);
}

// Roda a cada 4 ms, mesmo que o servidor web esteja ocupado
void cicloControle(void *) {
  atualizaPiscas();   // funciona mesmo com os motores desligados

  // a ordem importa: primeiro le o ultimo sinal, depois o relogio
  uint32_t sinal = ultimoSinal.load();
  if (ligado && millis() - sinal > TEMPO_SEM_SINAL_MS) ligado = false;

  atualizaBipe();

  if (!ligado) {
    desligaTudo();
    return;
  }

  digitalWrite(PINO_EN_TRACAO, HIGH);
  if (TEM_DIRECAO) {
    ligaDirecao();
    controlaDirecao();
    // se houver falha na direcao, a tracao tambem para
    if (estadoDirecao != PRONTA) {
      forcaAtual = 0;
      aplicaTracao(0);
      aceleradorSolto = false;
      return;
    }
  }

  int alvo = pedidoTracao.load() * FORCA_MAX / 100;
  // so anda depois que o celular enviar o acelerador no zero
  if (alvo == 0 && recebeuComando) aceleradorSolto = true;
  if (!aceleradorSolto) alvo = 0;

  // bloqueio da frente. A re continua liberada.
  if (alvo <= 0) {
    travaFrente = false;
  } else if (TEM_SENSOR && (obstaculo || sensorSemLeitura())) {
    travaFrente = true;
  }
  if (travaFrente) alvo = 0;   // com PWM em zero e EN ligado, o BTS7960 freia o motor

  if (alvo == 0) {
    forcaAtual = 0;
  } else if ((alvo > 0 && forcaAtual < 0) || (alvo < 0 && forcaAtual > 0)) {
    forcaAtual = 0;               // passa pelo zero antes de inverter
  } else if (abs(alvo) < abs(forcaAtual)) {
    forcaAtual = alvo;            // reduzir e imediato
  } else if (alvo > forcaAtual) {
    forcaAtual = min(forcaAtual + RAMPA, alvo);
  } else if (alvo < forcaAtual) {
    forcaAtual = max(forcaAtual - RAMPA, alvo);
  }
  aplicaTracao(forcaAtual);
}

// ---------------- PAGINA ----------------
// "mV,carga,situacao". Vazio quando nao ha INA219.
String textoBateria() {
  int mv = batMv;
  if (!TEM_INA219 || mv < 0) return "";
  return String(mv) + "," + String(batPct.load()) + "," + String(batSituacao.load());
}

bool sessaoValida() {
  return ligado && servidor.arg("k") == String(chaveSessao);
}

void respondeEstado() {
  String json = "{\"ligado\":";
  json += sessaoValida() ? "true" : "false";
  json += ",\"temDirecao\":";
  json += TEM_DIRECAO ? "true" : "false";
  json += ",\"direcao\":";
  json += String(estadoDirecao.load());
  // 0 sem sensor, 1 livre, 2 obstaculo, 3 sem leitura
  int situacao = !TEM_SENSOR ? 0 : sensorSemLeitura() ? 3 : obstaculo ? 2 : 1;
  json += ",\"sensor\":";
  json += String(situacao);
  json += ",\"dist\":";
  json += String(distanciaMm.load());
  json += ",\"trava\":";
  json += travaFrente ? "true" : "false";
  json += ",\"bat\":\"";
  json += textoBateria();
  json += "\"}";
  servidor.send(200, "application/json", json);
}

// a pagina le ao abrir, para montar a tela certa antes de ligar
void rotaAjustes() {
  String json = "{\"temDirecao\":";
  json += TEM_DIRECAO ? "true" : "false";
  json += ",\"temChave\":";
  json += "false";
  json += ",\"temSensor\":";
  json += TEM_SENSOR ? "true" : "false";
  json += ",\"bloq\":";
  json += String(DIST_BLOQUEIO_MM);
  json += ",\"temAngulo\":";
  json += DIRECAO_PASSO ? "true" : "false";
  json += ",\"alerta\":";
  json += String(DIST_ALERTA_MM);
  json += ",\"curso\":";
  json += String(cursoGraus.load());
  json += ",\"cursoMin\":";
  json += String(DIR_GRAUS_MIN);
  json += ",\"cursoMax\":";
  json += String(DIR_GRAUS_MAX);
  json += "}";
  servidor.send(200, "application/json", json);
}

void rotaLigar() {
  if (ligado) {
    servidor.send(409, "text/plain", "ja ligado");
    return;
  }
  chaveSessao = esp_random() | 1;
  pedidoTracao = 0;
  pedidoDirecao = 0;
  pedidoCentralizar = false;
  recebeuComando = false;
  ultimoSinal = millis();
  ligado = true;
  servidor.send(200, "text/plain", String(chaveSessao));
}

void rotaComando() {
  if (sessaoValida()) {
    pedidoTracao = constrain(servidor.arg("v").toInt(), -100L, 100L);
    pedidoDirecao = constrain(servidor.arg("s").toInt(), -100L, 100L);
    recebeuComando = true;
    ultimoSinal = millis();
  }
  respondeEstado();
}

void rotaCentralizar() {
  if (sessaoValida() && TEM_DIRECAO) pedidoCentralizar = true;
  respondeEstado();
}

// muda o angulo maximo da direcao, de cada lado, em graus. Fica salvo.
void rotaCurso() {
  int g = constrain(servidor.arg("g").toInt(), (long)DIR_GRAUS_MIN, (long)DIR_GRAUS_MAX);
  if (servidor.hasArg("g") && g != cursoGraus.load()) {
    cursoGraus = g;
    memoria.putInt("curso", g);
  }
  servidor.send(200, "text/plain", String(cursoGraus.load()));
}

void rotaParar() {   // aceita sempre, de qualquer sessao
  ligado = false;
  respondeEstado();
}

// "e", "d" e "f" (farol): 1 liga, 0 desliga. "m" troca o modo do farol. Sem eles, so informa o estado.
void rotaPisca() {
  if (servidor.hasArg("e")) piscaEsq = servidor.arg("e") == "1";
  if (servidor.hasArg("d")) piscaDir = servidor.arg("d") == "1";
  if (servidor.hasArg("f")) farol = servidor.arg("f") == "1";
  // "m": troca o modo do farol com um corte rapido de energia
  if (servidor.hasArg("m") && farol) farolApagadoAte = millis() + FAROL_PULSO_MS;
  String estado = piscaEsq ? "1" : "0";
  estado += piscaDir ? "1" : "0";
  estado += farol ? "1" : "0";
  estado += "|";                     // depois da barra vai a bateria, para a tela desligada
  estado += textoBateria();
  servidor.send(200, "text/plain", estado);
}

// icones e fontes nao mudam: o celular pode guardar
void enviaArquivo(const char *tipo, const uint8_t *dados, size_t tamanho) {
  servidor.sendHeader("Cache-Control", "max-age=86400");
  servidor.send_P(200, tipo, (PGM_P)dados, tamanho);
}

void setup() {
  // saidas em estado seguro antes de qualquer outra coisa
  pinMode(PINO_EN_TRACAO, OUTPUT);
  digitalWrite(PINO_EN_TRACAO, LOW);
  if (DIRECAO_PASSO) {
    pinMode(PINO_PUL, OUTPUT);
    digitalWrite(PINO_PUL, LOW);
    pinMode(PINO_DIR, OUTPUT);
    digitalWrite(PINO_DIR, INVERTE_PASSO ? LOW : HIGH);   // combina com sentidoFrente = true
    pinMode(PINO_ENA, OUTPUT);
    enaMotor(false);
  } else {
    pinMode(PINO_DIR_STBY, OUTPUT);
    digitalWrite(PINO_DIR_STBY, LOW);
    pinMode(PINO_DIR_IN1, OUTPUT);
    digitalWrite(PINO_DIR_IN1, LOW);
    pinMode(PINO_DIR_IN2, OUTPUT);
    digitalWrite(PINO_DIR_IN2, LOW);
    pinMode(PINO_DIR_PWM, OUTPUT);
    digitalWrite(PINO_DIR_PWM, LOW);
    pinMode(PINO_ENC_A, INPUT);
    pinMode(PINO_ENC_B, INPUT);
  }
  pinMode(PINO_PISCA_ESQ, OUTPUT);
  digitalWrite(PINO_PISCA_ESQ, LOW);
  pinMode(PINO_PISCA_DIR, OUTPUT);
  digitalWrite(PINO_PISCA_DIR, LOW);
  pinMode(PINO_FAROL, OUTPUT);
  digitalWrite(PINO_FAROL, LOW);
  pinMode(PINO_LUZ_RE, OUTPUT);
  digitalWrite(PINO_LUZ_RE, LOW);

  pinMode(PINO_BUZZER, OUTPUT);
  if (!BUZZER_PASSIVO) digitalWrite(PINO_BUZZER, !BUZZER_LIGADO);

  Serial.begin(115200);
  memoria.begin("minibaja", false);
  cursoGraus = constrain(memoria.getInt("curso", DIR_GRAUS_PADRAO), DIR_GRAUS_MIN, DIR_GRAUS_MAX);

  bool pwmOk = ledcAttach(PINO_RPWM, 5000, 8) && ledcAttach(PINO_LPWM, 5000, 8);
  if (!pwmOk) {
    Serial.println("Erro no PWM. Parado.");
    while (true) delay(1000);
  }
  aplicaTracao(0);
  if (DIRECAO_PASSO) {
    if (!iniciaPasso()) {
      Serial.println("Erro no temporizador do motor de passo. Parado.");
      while (true) delay(1000);
    }
  } else {
    if (!ledcAttach(PINO_DIR_PWM, 20000, 8)) {
      Serial.println("Erro no PWM da direcao. Parado.");
      while (true) delay(1000);
    }
    motorEscap(0);
    if (TEM_DIRECAO || MOSTRA_POSICAO) {
      encoderOk = iniciaEncoder();
      if (!encoderOk) Serial.println("Erro ao iniciar o contador do encoder.");
    }
  }
  if (BUZZER_PASSIVO && !ledcAttach(PINO_BUZZER, 2500, 8)) Serial.println("Erro no buzzer.");
  if (TEM_FITA) {
    // 8 blocos guardam a fita inteira: o envio nao falha quando o Wi-Fi esta ocupado
    fitaOk = rmtInit(PINO_FITA, RMT_TX_MODE, RMT_MEM_NUM_BLOCKS_8, 10000000) ||
             rmtInit(PINO_FITA, RMT_TX_MODE, RMT_MEM_NUM_BLOCKS_1, 10000000);
    if (fitaOk) fitaOk = rmtWrite(PINO_FITA, fitaBits, montaFita(false, false), 100);   // apaga o que acendeu ao ligar
    if (!fitaOk) Serial.println("Erro nas fitas de LED.");
  }
  if (TEM_SENSOR || TEM_INA219) xTaskCreatePinnedToCore(tarefaI2C, "i2c", 10240, nullptr, 1, nullptr, 1);

  esp_timer_create_args_t args = {};
  args.callback = cicloControle;
  args.name = "controle";
  args.skip_unhandled_events = true;   // evita passos em rajada apos um atraso
  esp_timer_handle_t timer;
  ESP_ERROR_CHECK(esp_timer_create(&args, &timer));
  ESP_ERROR_CHECK(esp_timer_start_periodic(timer, CICLO_US));

  WiFi.mode(WIFI_AP);
  if (!WiFi.softAP(WIFI_NOME, WIFI_SENHA, 1, 0, 1)) {   // aceita um celular
    Serial.println("Erro ao criar a rede Wi-Fi.");
  }
  WiFi.setSleep(false);

  servidor.on("/", HTTP_GET, []() { servidor.send_P(200, "text/html", PAGINA); });
  servidor.on("/manifest.webmanifest", HTTP_GET, []() {
    servidor.send_P(200, "application/manifest+json", MANIFESTO);
  });
  servidor.on("/icone-192.png", HTTP_GET, []() { enviaArquivo("image/png", ICONE_192, sizeof(ICONE_192)); });
  servidor.on("/icone-512.png", HTTP_GET, []() { enviaArquivo("image/png", ICONE_512, sizeof(ICONE_512)); });
  servidor.on("/apple-touch-icon.png", HTTP_GET, []() { enviaArquivo("image/png", ICONE_180, sizeof(ICONE_180)); });
  servidor.on("/barlow-600.woff2", HTTP_GET, []() { enviaArquivo("font/woff2", FONTE_600, sizeof(FONTE_600)); });
  servidor.on("/barlow-700.woff2", HTTP_GET, []() { enviaArquivo("font/woff2", FONTE_700, sizeof(FONTE_700)); });
  servidor.on("/ajustes", HTTP_POST, rotaAjustes);
  servidor.on("/ligar", HTTP_POST, rotaLigar);
  servidor.on("/comando", HTTP_POST, rotaComando);
  servidor.on("/centralizar", HTTP_POST, rotaCentralizar);
  servidor.on("/curso", HTTP_POST, rotaCurso);
  servidor.on("/parar", HTTP_POST, rotaParar);
  servidor.on("/pisca", HTTP_POST, rotaPisca);
  servidor.begin();

  Serial.print("Abra no celular: http://");
  Serial.println(WiFi.softAPIP());
}

void loop() {
  if (DIRECAO_PASSO && TESTE_DRIVER == 1) {
    enaMotor(true);
    digitalWrite(PINO_PUL, HIGH);
  } else if (DIRECAO_PASSO && TESTE_DRIVER == 2) {
    enaMotor(true);
    velocidadeAlvo = 400;
  }
  // para calibrar: mostra a posicao sempre que ela mudar
  if (MOSTRA_POSICAO) {
    static uint32_t ultimaImpressao = 0;
    static int ultimaPosicao = 0;
    if (millis() - ultimaImpressao >= 300) {
      ultimaImpressao = millis();
      int p = DIRECAO_PASSO ? (int)posicaoPassos : leEncoder();
      if (p != ultimaPosicao) {
        ultimaPosicao = p;
        Serial.print("Direcao: ");
        Serial.print(DIRECAO_PASSO ? p - zeroDirecao : p - zeroDirecao);
        Serial.println(DIRECAO_PASSO ? " passos a partir do centro" : " contagens a partir do centro");
      }
    }
  }
  servidor.handleClient();
  delay(1);
}
