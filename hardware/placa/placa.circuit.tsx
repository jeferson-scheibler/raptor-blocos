// Placa do mini baja: T7 em soquete, cinco fichas Phoenix de 3,5 mm e poucos componentes.
// Medidas provisórias, confira antes de mandar fabricar (veja LEIA-ME.md):
//   T7: fileiras internas a 22,86 mm uma da outra, fileira externa 2,54 mm para fora.
//   Ficha: STL 1550 (datasheet PTR): passo 3,5 mm, pino 0,8 mm quadrado, furo 1,2 mm.

const furoFicha = (n: number) => (
  <footprint>
    {Array.from({ length: n }, (_, i) => (
      <platedhole
        key={i}
        shape="circle"
        holeDiameter="1.2mm"
        outerDiameter="2.2mm"
        pcbX={(i - (n - 1) / 2) * 3.5}
        pcbY={0}
        portHints={[`pin${i + 1}`]}
      />
    ))}
  </footprint>
)

const furosT7 = () => {
  const xs = [-13.97, -11.43, 11.43, 13.97]
  const itens = []
  for (let c = 0; c < 4; c++) {
    for (let r = 0; r < 10; r++) {
      itens.push(
        <platedhole
          key={`${c}-${r}`}
          shape="circle"
          holeDiameter="1.0mm"
          outerDiameter="1.8mm"
          pcbX={xs[c]}
          pcbY={(4.5 - r) * 2.54}
          portHints={[`pin${c * 10 + r + 1}`]}
        />
      )
    }
  }
  return <footprint>{itens}</footprint>
}

// dois furos separados por "passo" no eixo x
const dois = (passo: number, furo = "0.9mm", pad = "1.8mm") => (
  <footprint>
    <platedhole shape="circle" holeDiameter={furo} outerDiameter={pad} pcbX={-passo / 2} pcbY={0} portHints={["pin1"]} />
    <platedhole shape="circle" holeDiameter={furo} outerDiameter={pad} pcbX={passo / 2} pcbY={0} portHints={["pin2"]} />
  </footprint>
)

const to92 = (
  <footprint>
    <platedhole shape="circle" holeDiameter="0.9mm" outerDiameter="1.7mm" pcbX={-2.54} pcbY={0} portHints={["pin1"]} />
    <platedhole shape="circle" holeDiameter="0.9mm" outerDiameter="1.7mm" pcbX={0} pcbY={0} portHints={["pin2"]} />
    <platedhole shape="circle" holeDiameter="0.9mm" outerDiameter="1.7mm" pcbX={2.54} pcbY={0} portHints={["pin3"]} />
  </footprint>
)

// pino da T7 -> rede
const T7: Record<number, string> = {
  1: "GND", 5: "DIR", 7: "SCL",
  13: "LPWM", 14: "TRIG_PE", 16: "ENA", 17: "FITA_ESP", 18: "V3V3", 19: "SDA",
  23: "BUZZER", 24: "TRIG_PD", 25: "TRIG_FAROL", 27: "GND", 28: "V5ESP", 29: "SERVO",
  31: "GND", 32: "EN_TRACAO", 33: "RPWM", 34: "PUL", 36: "XSHUT", 38: "TRIG_RE",
}

// fichas: rede de cada pino
const FICHAS: { nome: string; x: number; y: number; redes: string[] }[] = [
  { nome: "B1", x: -34, y: 42, redes: ["V12", "GND", "V5", "GND", "V12", "BZ_NEG", "GND", "GND"] },
  { nome: "B2", x: 0, y: 42, redes: ["RPWM", "LPWM", "EN_TRACAO", "V3V3", "GND", "V5", "SERVO", "GND"] },
  { nome: "B3", x: 34, y: 42, redes: ["PUL", "DIR", "ENA", "GND", "V3V3", "GND", "SCL", "SDA"] },
  { nome: "B4", x: -17, y: -42, redes: ["V3V3", "GND", "SCL", "SDA", "XSHUT", "V5", "FITA", "GND"] },
  { nome: "B5", x: 17, y: -42, redes: ["TRIG_PE", "GND", "TRIG_PD", "GND", "TRIG_FAROL", "GND", "TRIG_RE", "GND"] },
]

// nome curto impresso na placa
const ROTULO: Record<string, string> = {
  V12: "+12V", V5: "+5V", V3V3: "3V3", BZ_NEG: "BUZ-", EN_TRACAO: "EN", TRIG_FAROL: "TRIG_FAR",
}

const FORTES = new Set(["V12", "V5", "V5ESP", "BZ_NEG"])
const lig = (ref: string, pino: number, rede: string) => (
  <trace
    key={`${ref}-${pino}`}
    from={`.${ref} > .pin${pino}`}
    to={`net.${rede}`}
    thickness={FORTES.has(rede) ? "1mm" : "0.4mm"}
  />
)

export default () => (
  <board width="100mm" height="100mm" layers={2} minTraceWidth="0.4mm">
    <hole diameter="3.2mm" pcbX={-46} pcbY={46} />
    <hole diameter="3.2mm" pcbX={46} pcbY={46} />
    <hole diameter="3.2mm" pcbX={-46} pcbY={-46} />
    <hole diameter="3.2mm" pcbX={46} pcbY={-46} />

    <chip name="U1" footprint={furosT7()} pcbX={0} pcbY={0} />
    {Object.entries(T7).map(([p, r]) => lig("U1", Number(p), r))}
    <silkscreentext text="T7 V1.3 (antena para cima)" pcbX={0} pcbY={15.5} fontSize="1.4mm" />

    {FICHAS.map((f) => (
      <chip key={f.nome} name={f.nome} footprint={furoFicha(8)} pcbX={f.x} pcbY={f.y} />
    ))}
    {FICHAS.map((f) => f.redes.map((r, i) => lig(f.nome, i + 1, r)))}
    {FICHAS.map((f) => (
      <silkscreentext key={`t${f.nome}`} text={f.nome} pcbX={f.x - 16} pcbY={f.y} fontSize="2.2mm" />
    ))}
    {FICHAS.map((f) =>
      f.redes.map((r, i) => (
        <silkscreentext
          key={`p${f.nome}${i}`}
          text={ROTULO[r] ?? r}
          pcbX={f.x + (i - 3.5) * 3.5}
          pcbY={f.y + (f.y > 0 ? -7.2 : 7.2)}
          pcbRotation={90}
          fontSize="1.1mm"
        />
      ))
    )}
    <silkscreentext text="12 V so na B1" pcbX={-34} pcbY={31.5} fontSize="1.4mm" />
    <silkscreenpath route={[{ x: -15.5, y: -19.5 }, { x: 15.5, y: -19.5 }, { x: 15.5, y: 19.5 }, { x: -15.5, y: 19.5 }, { x: -15.5, y: -19.5 }]} />

    {/* 5 V da ESP e capacitores */}
    <chip name="D1" footprint={dois(10.16)} pcbX={33} pcbY={-18} />
    {lig("D1", 1, "V5")}{lig("D1", 2, "V5ESP")}
    <chip name="C1" footprint={dois(5)} pcbX={33} pcbY={24} />
    {lig("C1", 1, "V5")}{lig("C1", 2, "GND")}
    <chip name="C2" footprint={dois(3.5)} pcbX={33} pcbY={14} />
    {lig("C2", 1, "V5")}{lig("C2", 2, "GND")}

    {/* resistores */}
    <chip name="R1" footprint={dois(10.16)} pcbX={-33} pcbY={26} />
    {lig("R1", 1, "FITA_ESP")}{lig("R1", 2, "FITA")}
    <chip name="R2" footprint={dois(10.16)} pcbX={-33} pcbY={19} />
    {lig("R2", 1, "EN_TRACAO")}{lig("R2", 2, "GND")}
    <chip name="R3" footprint={dois(10.16)} pcbX={-33} pcbY={12} />
    {lig("R3", 1, "BUZZER")}{lig("R3", 2, "BASE")}
    <chip name="R4" footprint={dois(10.16)} pcbX={-33} pcbY={5} />
    {lig("R4", 1, "BASE")}{lig("R4", 2, "GND")}
    <chip name="R5" footprint={dois(10.16)} pcbX={-33} pcbY={-2} />
    {lig("R5", 1, "TRIG_RE")}{lig("R5", 2, "GND")}

    {/* buzzer */}
    <chip name="D2" footprint={dois(10.16)} pcbX={-33} pcbY={-9} />
    {lig("D2", 1, "BZ_NEG")}{lig("D2", 2, "V12")}
    <chip name="Q1" footprint={to92} pcbX={-33} pcbY={-17} />
    {lig("Q1", 1, "BZ_NEG")}{lig("Q1", 2, "BASE")}{lig("Q1", 3, "GND")}

    <silkscreentext text="+" pcbX={33 - 5} pcbY={26.5} fontSize="1.6mm" />
    <silkscreentext text="+" pcbX={33 - 3.5} pcbY={16.5} fontSize="1.6mm" />
    <silkscreentext text="K" pcbX={33 + 7} pcbY={-15.8} fontSize="1.4mm" />
    <silkscreentext text="K" pcbX={-33 + 7} pcbY={-6.8} fontSize="1.4mm" />
    <silkscreentext text="C1 1000uF" pcbX={33} pcbY={21} fontSize="1.2mm" />
    <silkscreentext text="C2 470uF" pcbX={33} pcbY={11} fontSize="1.2mm" />
    <silkscreentext text="D1 1N5819" pcbX={33} pcbY={-21} fontSize="1.2mm" />
    <silkscreentext text="D2 1N4148" pcbX={-33} pcbY={-12} fontSize="1.2mm" />
    <silkscreentext text="Q1 BC547" pcbX={-33} pcbY={-20} fontSize="1.2mm" />
    <silkscreentext text="R1 330" pcbX={-33} pcbY={28.8} fontSize="1.2mm" />
    <silkscreentext text="R2 10k" pcbX={-33} pcbY={21.8} fontSize="1.2mm" />
    <silkscreentext text="R3 1k" pcbX={-33} pcbY={14.8} fontSize="1.2mm" />
    <silkscreentext text="R4 10k" pcbX={-33} pcbY={7.8} fontSize="1.2mm" />
    <silkscreentext text="R5 10k opc." pcbX={-33} pcbY={0.8} fontSize="1.2mm" />
    <copperpour connectsTo="net.GND" layer="top" clearance="0.3mm" />
    <copperpour connectsTo="net.GND" layer="bottom" clearance="0.3mm" />
  </board>
)
