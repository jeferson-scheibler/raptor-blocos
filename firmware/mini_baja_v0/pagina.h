#pragma once
#include <Arduino.h>

const char PAGINA[] PROGMEM = R"HTML(<!doctype html>
<html lang="pt-BR">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1,maximum-scale=1,user-scalable=no,viewport-fit=cover">
<title>Mini Baja</title>
<meta name="theme-color" content="#1b1d20">
<meta name="mobile-web-app-capable" content="yes">
<meta name="apple-mobile-web-app-capable" content="yes">
<meta name="apple-mobile-web-app-title" content="Mini Baja">
<meta name="apple-mobile-web-app-status-bar-style" content="black">
<link rel="manifest" href="/manifest.webmanifest">
<link rel="icon" type="image/png" href="/icone-192.png">
<link rel="apple-touch-icon" href="/apple-touch-icon.png">
<link rel="preload" href="/barlow-700.woff2" as="font" type="font/woff2" crossorigin>
<style>
  @font-face{font-family:Baja;font-weight:600;font-display:swap;src:url(/barlow-600.woff2) format("woff2")}
  @font-face{font-family:Baja;font-weight:700;font-display:swap;src:url(/barlow-700.woff2) format("woff2")}
  /* laranja = ativo, vermelho = bloqueio ou parar */
  :root{--fundo:#1b1d20;--peca:#2b2e34;--cova:#121316;--borda:#3d424a;--texto:#f4f2ee;--apagado:#a3a9b2;--inativo:#5d636d;
        --laranja:#f26b1d;--laranja-sombra:#a2430c;--vermelho:#d3352f;--tinta:#1a120c}
  *{box-sizing:border-box;margin:0;padding:0;-webkit-tap-highlight-color:transparent}
  html,body{height:100%;overflow:hidden;overscroll-behavior:none;background:var(--fundo)}
  body{color:var(--texto);touch-action:none;user-select:none;-webkit-user-select:none;-webkit-touch-callout:none;
       font-family:Baja,sans-serif-condensed,"Avenir Next Condensed",system-ui,sans-serif;font-weight:600}
  #tela{height:100%;display:grid;gap:10px 12px;
        padding:max(8px,env(safe-area-inset-top)) max(12px,env(safe-area-inset-right))
                max(10px,env(safe-area-inset-bottom)) max(12px,env(safe-area-inset-left));
        grid-template-columns:minmax(0,1.08fr) minmax(0,1.2fr) minmax(0,.72fr);
        grid-template-rows:48px minmax(0,1fr);
        grid-template-areas:"topo topo topo" "mando frente tracao"}

  /* ---- topo ---- */
  header{grid-area:topo;display:flex;gap:8px;min-width:0}
  .nome{flex:1;min-width:0;display:flex;align-items:center;gap:10px}
  .titulo{min-width:0;display:flex;flex-direction:column;justify-content:center}
  /* selo de energia: cinza desligado, laranja ligado, vermelho sem contato */
  #selo{flex:none;width:40px;height:40px;border-radius:50%;background:var(--peca);fill:none;stroke:var(--inativo);
        stroke-width:3;stroke-linecap:round;stroke-linejoin:round}
  #selo .semRede{display:none}
  [data-estado=ligado] #selo{background:var(--laranja);stroke:var(--tinta)}
  [data-estado=sem] #selo{background:var(--vermelho);stroke:var(--texto)}
  [data-estado=sem] #selo .energia{display:none}
  [data-estado=sem] #selo .semRede{display:inline}
  .nome strong{font-size:21px;font-weight:700;line-height:1.05;white-space:nowrap}
  #estado{font-size:15px;line-height:1.2;color:var(--apagado);white-space:nowrap;overflow:hidden;text-overflow:ellipsis}
  /* bateria: carga em repouso e tensão agora */
  #bateria{margin-left:auto;flex:none;display:flex;align-items:center;gap:8px;padding-right:4px}
  #bateria[hidden]{display:none}
  #bateria svg{width:34px;height:18px;flex:none}
  #bateria .casca{fill:none;stroke:var(--apagado);stroke-width:2}
  #bateria .polo{fill:var(--apagado)}
  #nivel{fill:var(--texto)}
  #raio{display:none;fill:var(--fundo);stroke:var(--laranja);stroke-width:1.2;stroke-linejoin:round}
  #bateria .valores{display:flex;flex-direction:column;align-items:flex-end;line-height:1}
  #batPct{font-size:19px;font-weight:700}
  #batV{font-size:13px;color:var(--apagado);margin-top:2px}
  #bateria.fraca #nivel{fill:var(--vermelho)}
  #bateria.fraca #batPct{color:var(--vermelho)}
  #bateria.fraca .casca{stroke:var(--vermelho)}
  #bateria.carga #nivel{fill:var(--laranja)}
  #bateria.carga #raio{display:inline}
  button{font:inherit;font-weight:700;color:var(--texto);background:var(--peca);border:0;border-radius:6px;
         box-shadow:0 4px 0 var(--cova);margin-bottom:4px;touch-action:none;cursor:pointer}
  button:active:not(:disabled),button.apertado{transform:translateY(3px);box-shadow:0 1px 0 var(--cova)}
  button:focus-visible{outline:3px solid var(--texto);outline-offset:2px}
  button[hidden]{display:none}
  header button{font-size:18px;padding:0 16px;display:flex;align-items:center;justify-content:center;gap:8px}
  header button:disabled{cursor:default}
  #cheia svg{width:18px;height:18px;fill:none;stroke:var(--texto);stroke-width:2.6}
  header #som{padding:0;width:50px;flex:none}
  #som svg{width:26px;height:22px;fill:none;stroke:var(--texto);stroke-width:2.2;stroke-linecap:round;stroke-linejoin:round}
  #som .caixa{fill:var(--texto);stroke-width:1.5}
  #som .mudo,#som.calado .ondas{display:none}
  #som.calado .mudo{display:inline}
  #som.calado svg{stroke:var(--apagado)}
  #som.calado .caixa{fill:var(--apagado)}
  #centralizar:disabled{opacity:.4}
  /* ajuste do ângulo da direção */
  #ajuste{position:fixed;inset:0;z-index:5;display:none;align-items:center;justify-content:center;background:rgba(18,19,22,.82)}
  #ajuste.aberto{display:flex}
  #ajuste .caixa{background:var(--peca);border-radius:10px;box-shadow:0 4px 0 var(--cova);padding:16px 20px 18px;
                 display:flex;flex-direction:column;align-items:center;gap:12px;min-width:min(86vw,360px)}
  #ajuste h2{font-size:19px;font-weight:700;color:var(--apagado)}
  #ajuste .linha{display:flex;align-items:center;gap:14px}
  #ajuste .linha button{width:64px;height:56px;font-size:34px;line-height:1;padding:0;border-radius:8px;background:var(--fundo)}
  #ajuste .linha button:disabled{opacity:.35;cursor:default}
  #cursoValor{min-width:110px;text-align:center;font-size:52px;font-weight:700;line-height:1}
  #ajuste .nota{font-size:14px;color:var(--apagado);text-align:center;max-width:300px;line-height:1.25}
  #cursoPronto{width:100%;height:46px;font-size:20px;background:var(--laranja);color:var(--tinta);box-shadow:0 4px 0 var(--laranja-sombra)}
  #parar{background:var(--vermelho);box-shadow:0 4px 0 #85201c;min-width:128px;font-size:23px}

  /* ---- coluna do polegar esquerdo ---- */
  #mando{grid-area:mando;display:flex;flex-direction:column;gap:10px;min-height:0;min-width:0}
  nav{flex:1;display:grid;gap:10px 10px;grid-template-rows:minmax(0,1.9fr) minmax(0,1fr);min-height:0}
  nav button{display:flex;flex-direction:column;align-items:center;justify-content:center;gap:8px;min-height:0;overflow:hidden;
             font-size:18px;border-radius:10px}
  nav svg{width:min(58%,64px);max-height:56%;fill:var(--inativo);flex:0 1 auto}
  nav{grid-template-columns:repeat(6,1fr)}
  #piscaE,#piscaD{grid-column:span 3}
  #alerta,#farol,#modo{grid-column:span 2;flex-direction:column;gap:4px}
  #modo svg{width:30px;max-height:50%;fill:none;stroke:var(--inativo);stroke-width:4;stroke-linecap:round;stroke-linejoin:round}
  #modo:not(:disabled) svg{stroke:var(--texto)}
  #modo:disabled{opacity:.45;cursor:default}
  #alerta svg{width:34px;max-height:70%;fill:none;stroke:var(--inativo);stroke-width:5;stroke-linejoin:round}
  nav button.ativo{background:#3a281e;box-shadow:inset 0 0 0 2px var(--laranja),0 4px 0 var(--cova)}
  nav button.ativo svg{fill:var(--laranja)}
  nav button.ativo#alerta svg{fill:none;stroke:var(--laranja)}
  #farol svg{width:40px;max-height:70%;fill:var(--inativo);stroke:var(--inativo);stroke-width:4;stroke-linecap:round}
  nav button.ativo#farol svg{fill:var(--laranja);stroke:var(--laranja)}
  .apagado nav button.ativo:not(#farol) svg{opacity:.18}

  /* com direção: o mesmo painel em duas fileiras, mais baixo, para sobrar espaço para a barra da direção */
  .comDirecao nav{flex:none;grid-template-rows:60px 54px}
  .comDirecao #piscaE .rotulo,.comDirecao #piscaD .rotulo{display:none}
  .comDirecao #piscaE svg,.comDirecao #piscaD svg{width:44px;max-height:60%}
  .comDirecao #alerta,.comDirecao #farol,.comDirecao #modo{gap:2px;font-size:14px}
  .comDirecao #alerta svg{width:24px;max-height:55%}
  .comDirecao #farol svg{width:28px;max-height:55%}
  .comDirecao #modo svg{width:22px;max-height:55%}
  #cursoBotao svg{width:20px;height:20px;flex:none;fill:none;stroke:var(--texto);stroke-width:2.2;stroke-linecap:round}

  /* ---- comandos ---- */
  .area{position:relative;background:var(--cova);border-radius:16px;overflow:hidden;touch-action:none;
        box-shadow:inset 0 0 0 2px var(--borda),inset 0 6px 14px rgba(0,0,0,.45)}
  .area>span{position:absolute;left:0;right:0;pointer-events:none;text-align:center;font-size:20px;font-weight:700;color:var(--apagado);z-index:1}
  .trilho,.enchimento,.botao,.veto{position:absolute;pointer-events:none}
  .botao{z-index:2;top:50%;left:50%;transform:translate(-50%,-50%);border-radius:10px;background:#4b515a;
         box-shadow:inset 0 2px 0 rgba(255,255,255,.14),0 6px 0 #2a2d33,0 12px 18px rgba(0,0,0,.45);
         display:flex;align-items:center;justify-content:center;transition:top .14s ease-out,left .14s ease-out}
  .segurando .botao,.segurando .enchimento{transition:none}
  .vivo .botao{background:var(--laranja);box-shadow:inset 0 2px 0 rgba(255,255,255,.28),0 6px 0 var(--laranja-sombra),0 12px 18px rgba(0,0,0,.45)}
  .enchimento{background:rgba(242,107,29,.3);transition:top .14s ease-out,left .14s ease-out,width .14s ease-out,height .14s ease-out}

  #areaTracao{grid-area:tracao;min-height:0}
  #areaTracao .trilho{top:48px;bottom:48px;left:50%;width:12px;margin-left:-6px;border-radius:6px;background:var(--peca)}
  /* marcas de 25 em 25 por cento, como num rádio de controle */
  #areaTracao .marcas{position:absolute;pointer-events:none;left:10px;right:10px;top:64px;bottom:64px;
        background:repeating-linear-gradient(var(--borda) 0 2px,transparent 2px calc(12.5% - .25px));
        -webkit-mask:linear-gradient(90deg,#000 14px,transparent 14px calc(100% - 14px),#000 calc(100% - 14px));
        mask:linear-gradient(90deg,#000 14px,transparent 14px calc(100% - 14px),#000 calc(100% - 14px))}
  #areaTracao .marcas::after{content:"";position:absolute;left:0;right:0;bottom:0;height:2px;background:var(--borda)}
  #areaTracao .zero{position:absolute;pointer-events:none;left:0;right:0;top:50%;height:2px;margin-top:-1px;background:var(--inativo)}
  #areaTracao .enchimento{left:50%;width:12px;margin-left:-6px;top:50%;height:0;background:var(--laranja)}
  #areaTracao .botao{width:min(128px,80%);height:60px;flex-direction:column;gap:4px}
  .botao i{display:block;width:44%;height:3px;border-radius:2px;background:var(--tinta);opacity:.45}
  #forca{display:none;font-size:26px;font-weight:700;line-height:1;color:var(--tinta);font-variant-numeric:tabular-nums}
  .comForca #forca{display:block}
  .comForca .botao i:nth-of-type(2){display:none}
  #rotuloFrente{top:12px}
  #rotuloRe{bottom:12px}
  .veto{left:2px;right:2px;top:2px;height:calc(50% - 3px);border-radius:14px 14px 0 0;display:none;
        background:repeating-linear-gradient(135deg,rgba(211,53,47,.4) 0 12px,rgba(211,53,47,.1) 12px 24px)}
  .bloqueada{box-shadow:inset 0 0 0 2px var(--vermelho)}
  .bloqueada .veto{display:block}
  .area.bloqueada>#rotuloFrente{color:var(--texto)}
  /* empurrando contra o bloqueio: o punho avisa que não vai andar */
  .bloqueada.insistindo .botao{background:var(--vermelho);box-shadow:inset 0 2px 0 rgba(255,255,255,.2),0 6px 0 #85201c}
  .bloqueada.insistindo .botao i{background:var(--texto)}
  .bloqueada.insistindo #forca{color:var(--texto)}
  #areaTracao.bloqueada.insistindo .enchimento{background:var(--inativo)}

  #areaDirecao{flex:1;min-height:0;display:none}
  .comDirecao #areaDirecao{display:block}
  #areaDirecao .trilho{left:44px;right:44px;top:44%;height:12px;margin-top:-6px;border-radius:6px;background:var(--peca)}
  #areaDirecao .zero{position:absolute;pointer-events:none;left:50%;width:2px;margin-left:-1px;top:16%;height:56%;background:var(--borda)}
  #areaDirecao .enchimento{top:44%;height:12px;margin-top:-6px;left:50%;width:0;background:var(--laranja)}
  #areaDirecao .botao{top:44%;width:60px;height:min(92px,58%);gap:5px}
  #areaDirecao .botao i{width:3px;height:40%}
  #areaDirecao>span{bottom:8px;font-size:17px}

  /* ---- sensor ---- */
  #painel{grid-area:frente;display:flex;flex-direction:column;min-height:0;min-width:0}
  #frente{text-align:center;border-radius:10px;padding:2px 6px 6px;transition:background-color .12s}
  #medida{display:flex;justify-content:center;align-items:baseline;gap:5px;height:44px;white-space:nowrap}
  #numero{font-size:46px;font-weight:700;line-height:44px;font-variant-numeric:tabular-nums}
  #medida.palavra #numero{font-size:32px}
  #unidade{font-style:normal;font-size:21px;color:var(--apagado)}
  #aviso{display:block;font-size:16px;line-height:1.15;color:var(--apagado);min-height:18px}
  #frente.perigo{background:var(--vermelho)}
  #frente.perigo #aviso,#frente.perigo #unidade{color:var(--texto)}
  #pista{flex:1;position:relative;min-height:0;margin-top:4px}
  #leque{position:absolute;inset:0;width:100%;height:100%;overflow:hidden}
  .faixa{fill:var(--inativo);fill-opacity:.17}
  .ativoSensor .faixa.perto{fill:var(--vermelho);fill-opacity:.34}
  .ativoSensor .faixa.media{fill:var(--laranja);fill-opacity:.22}
  .ativoSensor .faixa.longe{fill:var(--apagado);fill-opacity:.1}
  .ativoSensor .faixa.sombra{fill-opacity:.07}
  .ativoSensor .faixa.perto.aqui{fill-opacity:.95}
  .ativoSensor .faixa.media.aqui{fill-opacity:.8}
  .ativoSensor .faixa.longe.aqui{fill-opacity:.3}
  .cota{font-size:14px;fill:var(--inativo)}
  .ativoSensor .cota{fill:var(--apagado)}
  #objeto{fill:none;stroke:var(--texto);stroke-width:7;stroke-linecap:round;display:none}
  #carro .roda{fill:#737a85}
  #carro .lataria{fill:#8b919c}
  [data-estado=ligado] #carro .lataria{fill:var(--laranja)}
  #carro .gaiola{fill:none;stroke:var(--fundo);stroke-width:3;stroke-linejoin:round}
  #carro .lanterna{fill:#4a4038}
  #carro.pe #lanternaE,#carro.pd #lanternaD{fill:#ffa63d}
  #carro.fa .farolCarro{fill:#fff4d6}
  .apagado #carro.pe #lanternaE,.apagado #carro.pd #lanternaD{fill:#4a4038}

  /* ---- ignição: aparece no lugar do sensor enquanto o baja está desligado ---- */
  #ignicao{position:absolute;left:50%;top:50%;width:var(--d,170px);height:calc(var(--d,170px) * .9);transform:translate(-50%,-50%);
           cursor:grab;touch-action:none;border-radius:24px;outline:none}
  #ignicao:focus-visible{box-shadow:0 0 0 3px var(--texto)}
  #ignicao svg{width:100%;height:100%;overflow:visible}
  #ignicao .marca{stroke:var(--apagado);stroke-width:4;stroke-linecap:round}
  #ignicao .marca.fim{stroke:var(--laranja)}
  #ignicao text{font-size:23px;font-weight:700;fill:var(--apagado);text-anchor:middle}
  #ignicao text.fim{fill:var(--laranja)}
  /* luz em volta do cilindro, que acende junto com o giro */
  #luz{fill:none;stroke:var(--laranja);stroke-width:4;stroke-linecap:round;opacity:0;transition:stroke-dashoffset .28s,opacity .2s}
  .gira{transform-origin:120px 128px;transition:transform .26s cubic-bezier(.3,1.6,.5,1)}
  #ignicao.girando{cursor:grabbing}
  #ignicao.girando .gira,#ignicao.girando #luz{transition:none}
  /* um empurrãozinho para mostrar o lado quando a pessoa só toca */
  #ignicao.dica .gira{animation:dica .55s ease-in-out}
  @keyframes dica{40%{transform:rotate(22deg)}70%{transform:rotate(-4deg)}}
  /* motor de partida: o conjunto treme até o motor pegar */
  #ignicao.ligando svg,#ignicao.tremendo svg{animation:tremor .09s linear infinite}
  @keyframes tremor{25%{transform:translate(1.4px,-.8px)}50%{transform:translate(-1.2px,.9px)}75%{transform:translate(.8px,1.1px)}}
  #ignicao.ligando{pointer-events:none}
  [data-estado=sem] #ignicao{opacity:.45}
  [data-estado=ligado] #ignicao:not(.saindo){display:none}
  #ignicao.saindo{pointer-events:none}
  #ignicao.some{opacity:0;transition:opacity .22s}
  #pista.partindo #leque{visibility:hidden}
  body:not([data-estado=ligado]) #leque{visibility:hidden}

  @media (orientation:portrait){
    #tela{grid-template-columns:minmax(0,1.3fr) minmax(0,1fr);
          grid-template-rows:auto minmax(0,1fr) minmax(220px,.95fr);
          grid-template-areas:"topo topo" "frente frente" "mando tracao"}
    header{flex-wrap:wrap;row-gap:6px}
    .nome{flex-basis:100%;height:44px;order:-2}
    header button{flex:1;height:46px;padding:0 6px;min-width:0;white-space:nowrap}
    #cheia{flex:0 0 54px}
    header #som{flex:0 0 54px;width:54px}
    #cheia .rotulo{display:none}
    #parar{min-width:0}
    #alerta,#farol,#modo{font-size:15px}
    header button{font-size:16px}
  }
  @media (orientation:portrait) and (max-height:640px){
    #tela{grid-template-rows:auto minmax(0,1fr) minmax(210px,1.1fr);gap:7px 10px}
    .nome{height:30px}
    .titulo{flex-direction:row;justify-content:flex-start;align-items:baseline;gap:10px}
    #selo{width:30px;height:30px}
    #bateria{gap:5px;padding-right:0}
    #bateria svg{width:24px;height:13px}
    #batPct{font-size:16px}
    #batV{display:none}
    header button{height:42px}
    #medida{height:34px}
    #numero{font-size:36px;line-height:34px}
    #medida.palavra #numero{font-size:26px}
    nav button{gap:3px;font-size:16px}
  }
  @media (orientation:landscape) and (max-width:700px){
    #cheia .rotulo{display:none}
    header button{padding:0 12px}
    #parar{min-width:96px}
  }
  @media (orientation:landscape) and (max-height:340px){
    #tela{grid-template-rows:42px minmax(0,1fr);gap:7px 10px}
    .nome{gap:8px}
    .nome strong{font-size:18px}
    #selo{width:34px;height:34px}
    #estado{font-size:14px}
    #frente{padding:4px 4px 5px}
    #medida{height:34px}
    #numero{font-size:35px;line-height:34px}
    #medida.palavra #numero{font-size:26px}
    #unidade{font-size:17px}
    #aviso{font-size:14px}
    nav button{gap:4px;font-size:16px}
    .comDirecao nav{grid-template-rows:44px 40px}
    .comDirecao #alerta,.comDirecao #farol,.comDirecao #modo{font-size:12px}
    .comDirecao #alerta svg,.comDirecao #farol svg,.comDirecao #modo svg{width:20px}
    #areaDirecao>span{font-size:14px;bottom:5px}
  }
  @media (prefers-reduced-motion:reduce){
    .botao,.enchimento,#frente,.gira,#luz{transition:none}
    #ignicao.dica .gira,#ignicao.ligando svg,#ignicao.tremendo svg{animation:none}
  }
</style>
</head>
<body data-estado="desligado">
<div id="tela">
<header>
  <div class="nome">
    <svg id="selo" viewBox="0 0 40 40" aria-hidden="true">
      <path class="energia" d="M20 10v10M14.5 13.8a10 10 0 1 0 11 0"/>
      <path class="semRede" d="M10 17.5a15 15 0 0 1 20 0M14.5 22.5a8.5 8.5 0 0 1 11 0M20 28h.01M11 10l18 21"/>
    </svg>
    <div class="titulo"><strong>Mini Baja</strong><div id="estado" role="status">Desligado</div></div>
    <div id="bateria" hidden role="img" aria-label="Bateria">
      <svg viewBox="0 0 34 18" aria-hidden="true">
        <rect class="casca" x="1" y="1" width="28" height="16" rx="3"/><rect class="polo" x="30" y="5.5" width="3" height="7" rx="1"/>
        <rect id="nivel" x="4" y="4" width="0" height="10" rx="1.2"/>
        <path id="raio" d="M17 2.5 11 10h4.5l-1.5 5.5 6-7.5h-4.5z"/>
      </svg>
      <div class="valores"><b id="batPct"></b><span id="batV"></span></div>
    </div>
  </div>
  <button id="som" aria-label="Som" aria-pressed="true">
    <svg viewBox="0 0 24 20" aria-hidden="true"><path class="caixa" d="M2 7h4l6-5v16l-6-5H2z"/><path class="ondas" d="M15.500 6.500a5 5 0 0 1 0 7M18.500 3.500a9.500 9.500 0 0 1 0 13"/><path class="mudo" d="M15.500 7l6 6M21.500 7l-6 6"/></svg>
  </button>
  <button id="cheia" hidden aria-label="Tela cheia">
    <svg viewBox="0 0 18 18" aria-hidden="true"><path d="M1.5 6V1.5H6M12 1.5h4.5V6M16.5 12v4.5H12M6 16.5H1.5V12"/></svg><span class="rotulo">Tela cheia</span>
  </button>
  <button id="centralizar" disabled hidden>Centralizar</button>
  <button id="cursoBotao" hidden aria-haspopup="dialog" aria-label="Ângulo da direção"><svg viewBox="0 0 24 24" aria-hidden="true"><circle cx="12" cy="12" r="9.500"/><path d="M3 11h6.500M14.500 11H21M12 14v7"/></svg><span id="cursoGraus"></span></button>
  <button id="parar">Parar</button>
</header>

<div id="mando">
  <nav>
    <button id="piscaE" aria-label="Pisca esquerdo" aria-pressed="false">
      <svg viewBox="0 0 48 40" aria-hidden="true"><path d="M1 20 21 1v10h26v18H21v10z"/></svg><span class="rotulo">Esquerda</span>
    </button>
    <button id="piscaD" aria-label="Pisca direito" aria-pressed="false">
      <svg viewBox="0 0 48 40" aria-hidden="true"><path d="M47 20 27 1v10H1v18h26v10z"/></svg><span class="rotulo">Direita</span>
    </button>
    <button id="alerta" aria-label="Pisca alerta" aria-pressed="false">
      <svg viewBox="0 0 48 42" aria-hidden="true"><path d="M24 5 44 37H4z"/></svg><span class="rotulo">Alerta</span>
    </button>
    <button id="farol" aria-label="Faróis" aria-pressed="false">
      <svg viewBox="0 0 48 40" aria-hidden="true"><path d="M21 5C9 5 3 12 3 20s6 15 18 15z" stroke="none"/><path d="M28 9l16 3M28 17l16 3M28 25l16 3M28 33l16 3"/></svg><span class="rotulo">Farol</span>
    </button>
    <button id="modo" aria-label="Trocar o modo do farol" disabled>
      <svg viewBox="0 0 40 40" aria-hidden="true"><path d="M33 20a13 13 0 1 1-4-9.4M30 4v7h-7"/></svg><span class="rotulo">Modo</span>
    </button>
  </nav>
  <div class="area" id="areaDirecao">
    <div class="trilho"></div><div class="zero"></div><div class="enchimento"></div>
    <div class="botao"><i></i><i></i><i></i></div>
    <span>Direção</span>
  </div>
</div>

<section id="painel">
  <div id="frente"><div id="medida" class="palavra"><b id="numero">Parado</b><i id="unidade"></i></div><span id="aviso">Gire a chave para dar partida</span></div>
  <div id="pista">
    <svg id="leque" aria-hidden="true">
      <g id="faixas"></g>
      <path id="objeto"/>
      <text class="cota" id="cotaBloqueio"></text>
      <text class="cota" id="cotaAlerta"></text>
      <g id="carro">
        <g class="roda">
          <rect x="2" y="4" width="15" height="22" rx="4"/><rect x="57" y="4" width="15" height="22" rx="4"/>
          <rect x="0" y="42" width="18" height="27" rx="4"/><rect x="56" y="42" width="18" height="27" rx="4"/>
        </g>
        <path class="lataria" d="M16 13h42v5H47l7 20v15h4v6h-4v5H20v-5h-4v-6h4V38l7-20H16z"/>
        <path class="gaiola" d="M26 34h22l2 22H24zM26 34l24 22M48 34 24 56"/>
        <rect class="lanterna" id="lanternaE" x="21" y="63" width="11" height="8" rx="2"/>
        <rect class="lanterna" id="lanternaD" x="42" y="63" width="11" height="8" rx="2"/>
        <rect class="lanterna farolCarro" x="21" y="8" width="11" height="6" rx="2"/>
        <rect class="lanterna farolCarro" x="42" y="8" width="11" height="6" rx="2"/>
      </g>
    </svg>
    <div id="ignicao" role="button" tabindex="0" aria-label="Ignição. Gire a chave para dar partida">
      <svg viewBox="0 0 240 216" aria-hidden="true">
        <defs>
          <linearGradient id="cromo" x1="0" y1="0" x2=".75" y2="1">
            <stop offset="0" stop-color="#eef1f5"/><stop offset=".28" stop-color="#9aa1ab"/><stop offset=".5" stop-color="#4a5059"/>
            <stop offset=".68" stop-color="#b9bfc8"/><stop offset=".86" stop-color="#6a717b"/><stop offset="1" stop-color="#343941"/>
          </linearGradient>
          <radialGradient id="escovado" cx=".4" cy=".32" r=".75">
            <stop offset="0" stop-color="#c9ced6"/><stop offset=".55" stop-color="#7d848e"/><stop offset="1" stop-color="#454a53"/>
          </radialGradient>
          <linearGradient id="plastico" x1="0" y1="0" x2="1" y2="0">
            <stop offset="0" stop-color="#17191d"/><stop offset=".26" stop-color="#4a505a"/><stop offset=".52" stop-color="#2a2e35"/>
            <stop offset="1" stop-color="#121317"/>
          </linearGradient>
          <filter id="desfoque" x="-60%" y="-40%" width="220%" height="180%"><feGaussianBlur stdDeviation="4"/></filter>
        </defs>

        <circle cx="120" cy="134" r="73" fill="#000" opacity=".5" filter="url(#desfoque)"/>
        <circle cx="120" cy="128" r="72" fill="url(#cromo)"/>
        <circle cx="120" cy="128" r="65" fill="url(#cromo)" transform="rotate(180 120 128)"/>
        <circle cx="120" cy="128" r="60.5" fill="#0c0d0f"/>
        <circle id="luz" cx="120" cy="128" r="53" transform="rotate(-90 120 128)" stroke-dasharray="333" stroke-dashoffset="333"/>

        <!-- cilindro -->
        <circle cx="120" cy="128" r="46" fill="url(#cromo)"/>
        <circle cx="120" cy="128" r="42.500" fill="url(#escovado)"/>
        <g fill="none" stroke="#fff" opacity=".13"><circle cx="120" cy="128" r="37"/><circle cx="120" cy="128" r="31"/><circle cx="120" cy="128" r="25"/></g>
        <g class="gira"><path d="M120 89v7M120 160v7" stroke="#1b1d20" stroke-width="5" stroke-linecap="round"/></g>

        <!-- chave: a sombra e a lateral ficam um pouco abaixo, para dar volume -->
        <g transform="translate(3 17)" opacity=".55" filter="url(#desfoque)"><g class="gira"><path d="M120 70c12 0 19 6 19 15v86c0 9-7 15-19 15s-19-6-19-15V85c0-9 7-15 19-15z" fill="#000"/></g></g>
        <g transform="translate(0 8)"><g class="gira"><path d="M120 70c12 0 19 6 19 15v86c0 9-7 15-19 15s-19-6-19-15V85c0-9 7-15 19-15z" fill="#08090a"/></g></g>
        <g transform="translate(0 4)"><g class="gira"><path d="M120 70c12 0 19 6 19 15v86c0 9-7 15-19 15s-19-6-19-15V85c0-9 7-15 19-15z" fill="#121317"/></g></g>
        <g class="gira" id="chaveGiro">
          <path d="M120 70c12 0 19 6 19 15v86c0 9-7 15-19 15s-19-6-19-15V85c0-9 7-15 19-15z" fill="url(#plastico)" stroke="#5b626d" stroke-width="1.2"/>
          <path d="M120 75c8.500 0 13.500 4 13.500 11v84c0 7-5 11-13.500 11s-13.500-4-13.500-11V86c0-7 5-11 13.500-11z" fill="none" stroke="#fff" stroke-opacity=".09" stroke-width="1.500"/>
          <rect x="117.500" y="80" width="5" height="19" rx="2.500" fill="#f26b1d"/>
          <circle cx="120" cy="128" r="14.500" fill="url(#cromo)"/>
          <circle cx="120" cy="128" r="11.800" fill="#16181b"/>
          <g transform="translate(112.600 120.800) scale(.2)">
            <path fill="#c3c9d1" d="M2 4h15v22H2zM57 4h15v22H57zM0 42h18v27H0zM56 42h18v27H56z"/>
            <path fill="#f26b1d" d="M16 13h42v5H47l7 20v15h4v6h-4v5H20v-5h-4v-6h4V38l7-20H16z"/>
          </g>
          <circle cx="120" cy="171" r="6.500" fill="#08090a" stroke="#7b828d" stroke-width="2"/>
        </g>

        <!-- posições gravadas em volta -->
        <path class="marca" d="M120 44v8"/>
        <path class="marca fim" d="M197.800 114.300l7.900-1.400"/>
        <text x="120" y="33">OFF</text>
        <text class="fim" x="217" y="139">ON</text>
      </svg>
    </div>
  </div>
</section>

<div class="area" id="areaTracao">
  <div class="veto"></div><div class="marcas"></div><div class="trilho"></div><div class="zero"></div><div class="enchimento"></div>
  <span id="rotuloFrente">Frente</span><span id="rotuloRe">Ré</span>
  <div class="botao"><i></i><b id="forca"></b><i></i><i></i></div>
</div>
</div>
<div id="ajuste" role="dialog" aria-modal="true" aria-labelledby="ajusteTitulo">
  <div class="caixa">
    <h2 id="ajusteTitulo">Ângulo da direção, de cada lado</h2>
    <div class="linha">
      <button id="cursoMenos" aria-label="Diminuir um grau">&minus;</button>
      <b id="cursoValor"></b>
      <button id="cursoMais" aria-label="Aumentar um grau">+</button>
    </div>
    <div class="nota">Ângulo do eixo do motor. Aumente aos poucos, com as rodas livres.</div>
    <button id="cursoPronto">Pronto</button>
  </div>
</div>
<script>
const $ = id => document.getElementById(id);
const textosDirecao = ['Aperte Centralizar', 'Procurando a chave', 'Centralizando', 'Pronto para dirigir', 'Falha na direção. Aperte Parar'];
const SEM_RESPOSTA_MS = 700;
let chave = null, ocupado = false, tracao = 0, direcao = 0, ultimaResposta = 0;
let semContato = false, falhas = 0, bloqueado = false;
let ajustes = {temDirecao: false, temChave: false, temSensor: true, bloq: 400, alerta: 1200, curso: 35, cursoMin: 5, cursoMax: 45, temAngulo: true};
const solta = [];

function vibra(padrao) {
  try { if (navigator.vibrate) navigator.vibrate(padrao); } catch (e) {}
}
function texto(el, valor) {
  if (el.textContent !== valor) el.textContent = valor;
}

// ---------- comandos de arrastar ----------
function controle(id, vertical, muda) {
  const area = $(id), punho = area.querySelector('.botao'), cheio = area.querySelector('.enchimento');
  const borda = vertical ? 68 : 44;       // distância mínima do centro do punho até a ponta
  let dedo = null, atual = 0;
  function mostra(v) {
    atual = v;
    muda(v);
    const f = Math.abs(v) / 100;
    const desvio = '(50% - ' + borda + 'px) * ' + f;
    if (vertical) {
      punho.style.top = 'calc(50% ' + (v > 0 ? '-' : '+') + ' ' + desvio + ')';
      cheio.style.top = v > 0 ? 'calc(50% - ' + desvio + ')' : '50%';
      cheio.style.height = 'calc(' + desvio + ')';
      area.classList.toggle('comForca', v !== 0);
      area.classList.toggle('insistindo', v > 0);
      $('forca').textContent = Math.abs(v) + '%';
    } else {
      punho.style.left = 'calc(50% ' + (v < 0 ? '-' : '+') + ' ' + desvio + ')';
      cheio.style.left = v < 0 ? 'calc(50% - ' + desvio + ')' : '50%';
      cheio.style.width = 'calc(' + desvio + ')';
    }
  }
  function move(e) {
    if (e.pointerId !== dedo) return;
    const r = area.getBoundingClientRect();
    const p = vertical ? 1 - (e.clientY - r.top) / r.height : (e.clientX - r.left) / r.width;
    let v = Math.round(Math.max(-100, Math.min(100, (p - 0.5) * 260)));
    if (Math.abs(v) < 8) v = 0;
    if (v !== atual) mostra(v);
  }
  function fim(e) {
    if (e && e.pointerId !== dedo) return;
    dedo = null;
    area.classList.remove('segurando');
    mostra(0);
  }
  area.addEventListener('pointerdown', e => {
    if (dedo !== null || !chave) return;
    dedo = e.pointerId;
    area.setPointerCapture(dedo);
    area.classList.add('segurando');
    move(e);
  });
  area.addEventListener('pointermove', move);
  area.addEventListener('pointerup', fim);
  area.addEventListener('pointercancel', fim);
  area.addEventListener('lostpointercapture', fim);
  solta.push(() => { dedo = null; area.classList.remove('segurando'); mostra(0); });
}
controle('areaDirecao', false, v => direcao = v);
controle('areaTracao', true, v => tracao = v);

// ---------- leque do sensor ----------
const NS = 'http://www.w3.org/2000/svg';
let geo = null, faixas = [], alvoObjeto = null, objetoMostrado = null, animando = false;
let leitura = {ativo: false, dist: -1};

const alcance = () => ajustes.alerta * 1.25;
function ponto(r, ang) {
  return (geo.cx + r * Math.sin(ang)).toFixed(1) + ' ' + (geo.ay - r * Math.cos(ang)).toFixed(1);
}
function setor(r1, r2) {
  const a = geo.angulo;
  return `M${ponto(r2, -a)}A${r2} ${r2} 0 0 1 ${ponto(r2, a)}L${ponto(r1, a)}A${r1} ${r1} 0 0 0 ${ponto(r1, -a)}Z`;
}
const raio = d => geo.r0 + Math.min(d, alcance()) / alcance() * geo.R;

function montaLeque() {
  const largura = $('pista').clientWidth, altura = $('pista').clientHeight;
  if (!largura || !altura) return;
  $('ignicao').style.setProperty('--d', Math.floor(Math.min(altura * 1.08, largura * .94, 260)) + 'px');
  const s = Math.max(.45, Math.min(1.2, altura * .3 / 72, largura * .36 / 74));
  const bico = altura - 72 * s + 8 * s;         // ponta da frente do baja
  const r0 = 46 * s, R = Math.max(20, bico - 10);
  const seno = Math.min(Math.sin(40 * Math.PI / 180), Math.max(.2, (largura / 2 - 48) / (r0 + R)));
  geo = {cx: largura / 2, ay: bico + r0, r0, R, angulo: Math.asin(seno)};
  $('carro').setAttribute('transform', `translate(${geo.cx - 37 * s} ${altura - 72 * s}) scale(${s})`);

  // uma faixa vermelha, quatro de aproximação e uma de fundo
  const passo = (ajustes.alerta - ajustes.bloq) / 4;
  const limites = [[0, ajustes.bloq, 'perto']];
  for (let i = 0; i < 4; i++) limites.push([ajustes.bloq + i * passo, ajustes.bloq + (i + 1) * passo, 'media']);
  limites.push([ajustes.alerta, alcance(), 'longe']);
  $('faixas').textContent = '';
  faixas = limites.map(([de, ate, tipo]) => {
    const p = document.createElementNS(NS, 'path');
    p.setAttribute('d', setor(raio(de) + 1.5, raio(ate) - 1.5));
    p.setAttribute('class', 'faixa ' + tipo);
    $('faixas').appendChild(p);
    return {de, ate, p};
  });
  for (const [id, d] of [['cotaBloqueio', ajustes.bloq], ['cotaAlerta', ajustes.alerta]]) {
    const r = raio(d);
    $(id).setAttribute('x', geo.cx + r * seno + 5);
    $(id).setAttribute('y', geo.ay - r * Math.cos(geo.angulo) + 5);
    $(id).textContent = Math.round(d / 10) + ' cm';
  }
  pintaLeque();
}

function pintaLeque() {
  if (!geo) return;
  $('leque').classList.toggle('ativoSensor', leitura.ativo);
  const ve = leitura.ativo && leitura.dist >= 0 && leitura.dist <= alcance();
  let achou = false;
  for (const f of faixas) {
    const aqui = ve && !achou && leitura.dist <= f.ate;
    f.p.classList.toggle('aqui', aqui);
    f.p.classList.toggle('sombra', achou);       // atrás do objeto o sensor não enxerga
    if (aqui) achou = true;
  }
  alvoObjeto = ve ? leitura.dist : null;
  if (!ve) {
    objetoMostrado = null;
    $('objeto').style.display = 'none';
  } else if (!animando) {
    animando = true;
    requestAnimationFrame(moveObjeto);
  } else if (objetoMostrado !== null) {
    desenhaObjeto();
  }
}
function desenhaObjeto() {
  const r = raio(objetoMostrado), a = geo.angulo * .82;
  $('objeto').setAttribute('d', `M${ponto(r, -a)}A${r} ${r} 0 0 1 ${ponto(r, a)}`);
  $('objeto').style.display = 'inline';
}
function moveObjeto() {   // aproxima o arco aos poucos, para não tremer
  if (alvoObjeto === null) { animando = false; return; }
  objetoMostrado = objetoMostrado === null ? alvoObjeto : objetoMostrado + (alvoObjeto - objetoMostrado) * .35;
  const chegou = Math.abs(alvoObjeto - objetoMostrado) < 2;
  if (chegou) objetoMostrado = alvoObjeto;
  desenhaObjeto();
  if (chegou) animando = false;
  else requestAnimationFrame(moveObjeto);
}
new ResizeObserver(montaLeque).observe($('pista'));

function mostraSensor(grande, unidade, aviso, perigo) {
  texto($('numero'), grande);
  texto($('unidade'), unidade);
  $('medida').classList.toggle('palavra', unidade === '');
  texto($('aviso'), aviso);
  $('frente').classList.toggle('perigo', perigo);
}
function mostraBloqueio(sim) {
  if (sim && !bloqueado) vibra([70, 50, 70]);
  bloqueado = sim;
  $('areaTracao').classList.toggle('bloqueada', sim);
  texto($('rotuloFrente'), sim ? 'Bloqueada' : 'Frente');
}

function aplicaAjustes() {
  $('tela').classList.toggle('comDirecao', ajustes.temDirecao);
  $('centralizar').hidden = !ajustes.temDirecao;
  $('cursoBotao').hidden = !ajustes.temDirecao || !ajustes.temAngulo;
  mostraCurso();
  montaLeque();
}

// ---------- ângulo da direção ----------
let cursoTimer = null;
function mostraCurso() {
  texto($('cursoValor'), ajustes.curso + '°');
  texto($('cursoGraus'), ajustes.curso + '°');
  $('cursoMenos').disabled = ajustes.curso <= ajustes.cursoMin;
  $('cursoMais').disabled = ajustes.curso >= ajustes.cursoMax;
}
function mudaCurso(delta) {
  ajustes.curso = Math.min(ajustes.cursoMax, Math.max(ajustes.cursoMin, ajustes.curso + delta));
  mostraCurso();
  vibra(10);
  clearTimeout(cursoTimer);
  cursoTimer = setTimeout(() => envia('/curso?g=' + ajustes.curso, 800).catch(() => {}), 250);
}
$('cursoBotao').onclick = () => $('ajuste').classList.add('aberto');
$('cursoPronto').onclick = () => $('ajuste').classList.remove('aberto');
$('ajuste').addEventListener('click', e => { if (e.target === $('ajuste')) $('ajuste').classList.remove('aberto'); });
$('cursoMenos').onclick = () => mudaCurso(-1);
$('cursoMais').onclick = () => mudaCurso(1);

// ---------- som da ignição ----------
// feito na hora pelo navegador: não precisa de arquivo nem de internet
let audio = null, partidaSom = null, comSom = true;
try { comSom = localStorage.getItem('som') !== 'nao'; } catch (e) {}

function preparaAudio() {
  if (!comSom) return null;
  try {
    if (!audio) {
      const Contexto = window.AudioContext || window.webkitAudioContext;
      if (!Contexto) return null;
      audio = new Contexto();
    }
    if (audio.state !== 'running') audio.resume().catch(() => {});
  } catch (e) { return null; }
  return audio;
}
function montaSaida(ctx) {
  const volume = ctx.createGain(), limite = ctx.createDynamicsCompressor();
  volume.gain.value = 1.3;
  volume.connect(limite);
  limite.connect(ctx.destination);
  return volume;
}
function chiado(ctx, destino, t, duracao, tipo, freq, q, forca) {
  if (!ctx.amostraRuido) {
    ctx.amostraRuido = ctx.createBuffer(1, ctx.sampleRate, ctx.sampleRate);
    const d = ctx.amostraRuido.getChannelData(0);
    for (let i = 0; i < d.length; i++) d[i] = Math.random() * 2 - 1;
  }
  const fonte = ctx.createBufferSource(), filtro = ctx.createBiquadFilter(), g = ctx.createGain();
  fonte.buffer = ctx.amostraRuido;
  filtro.type = tipo;
  filtro.frequency.value = freq;
  filtro.Q.value = q;
  g.gain.setValueAtTime(forca, t);
  g.gain.exponentialRampToValueAtTime(.001, t + duracao);
  fonte.connect(filtro).connect(g).connect(destino);
  fonte.start(t, Math.random() * .8);
  fonte.stop(t + duracao);
}
function toque(ctx, destino, t, duracao, forma, de, ate, forca) {
  const o = ctx.createOscillator(), g = ctx.createGain();
  o.type = forma;
  o.frequency.setValueAtTime(de, t);
  o.frequency.exponentialRampToValueAtTime(ate, t + duracao);
  g.gain.setValueAtTime(forca, t);
  g.gain.exponentialRampToValueAtTime(.001, t + duracao);
  o.connect(g).connect(destino);
  o.start(t);
  o.stop(t + duracao);
}
function somClique(ctx, destino, t, forca) {
  chiado(ctx, destino, t, .018, 'bandpass', 3400, 1.4, forca);
  toque(ctx, destino, t + .004, .035, 'triangle', 520, 190, forca * .7);
}
// motor de arranque: zumbido que perde força a cada compressão
function somArranque(ctx, destino, t, duracao) {
  const o = ctx.createOscillator(), filtro = ctx.createBiquadFilter(), g = ctx.createGain();
  o.type = 'sawtooth';
  filtro.type = 'lowpass';
  filtro.frequency.value = 1500;
  o.frequency.setValueAtTime(150, t);
  g.gain.setValueAtTime(.001, t);
  for (let k = 0; k * .11 < duracao; k++) {
    const i = t + k * .11;
    o.frequency.linearRampToValueAtTime(228, i + .03);
    o.frequency.linearRampToValueAtTime(168, i + .085);
    g.gain.linearRampToValueAtTime(.14, i + .03);
    g.gain.linearRampToValueAtTime(.3, i + .085);
    g.gain.linearRampToValueAtTime(.1, i + .108);
    chiado(ctx, destino, i + .075, .05, 'lowpass', 620, .8, .5);
  }
  g.gain.linearRampToValueAtTime(.001, t + duracao + .1);
  o.connect(filtro).connect(g).connect(destino);
  o.start(t);
  o.stop(t + duracao + .12);
}
// motor monocilíndrico pegando: acelera um pouco, cai na marcha lenta e some
function somMotor(ctx, destino, t) {
  let i = 0;
  while (i < 1.9) {
    const giros = i < .35 ? 17 + i / .35 * 27 : i < .95 ? 44 - (i - .35) / .6 * 26 : 18;
    const volume = i < .12 ? .7 + i * 2.5 : i < 1.15 ? 1 : Math.max(.02, 1 - (i - 1.15) / .75);
    const varia = .85 + Math.random() * .3;
    chiado(ctx, destino, t + i, .048, 'lowpass', 950, .9, .75 * volume * varia);
    toque(ctx, destino, t + i, .062, 'sawtooth', 190, 78, .42 * volume * varia);
    i += (.94 + Math.random() * .12) / giros;
  }
}

function calaSom() {
  if (!partidaSom) return;
  const {saida} = partidaSom;
  partidaSom = null;
  saida.gain.setTargetAtTime(0, audio.currentTime, .025);
  setTimeout(() => saida.disconnect(), 250);
}
function iniciaSomPartida() {
  calaSom();
  const ctx = preparaAudio();
  if (!ctx) return;
  const t = ctx.currentTime + .02, saida = montaSaida(ctx);
  const arranque = ctx.createGain();
  arranque.connect(saida);
  somClique(ctx, saida, t, .6);
  somArranque(ctx, arranque, t + .04, 1.2);
  partidaSom = {saida, arranque, t};
}
// só toca o motor pegando depois que a ESP confirma que ligou
function somPegou() {
  if (!partidaSom) return;
  const quando = Math.max(audio.currentTime + .02, partidaSom.t + .48);
  partidaSom.arranque.gain.setValueAtTime(1, quando - .03);
  partidaSom.arranque.gain.linearRampToValueAtTime(0, quando + .05);
  somMotor(audio, partidaSom.saida, quando);
}
function estalo(forca) {
  const ctx = preparaAudio();
  if (!ctx) return;
  if (!ctx.saidaCliques) ctx.saidaCliques = montaSaida(ctx);   // uma só para todos os estalos
  somClique(ctx, ctx.saidaCliques, ctx.currentTime + .01, forca);
}
function mostraSom() {
  $('som').classList.toggle('calado', !comSom);
  $('som').setAttribute('aria-pressed', comSom);
}
$('som').onclick = () => {
  comSom = !comSom;
  try { localStorage.setItem('som', comSom ? 'sim' : 'nao'); } catch (e) {}
  if (!comSom) calaSom();
  else estalo(.5);
  mostraSom();
};
mostraSom();
// no celular o navegador só libera o áudio quando o dedo sai da tela
for (const evento of ['pointerup', 'touchend', 'keydown'])
  document.addEventListener(evento, () => { if (audio || evento !== 'keydown') preparaAudio(); }, true);

// ---------- ignição ----------
const VOLTA = 80;                    // graus entre Desligado e Ligar
let giro = null;
function giraChave(graus) {
  if (graus === 0) giro = null;
  document.querySelectorAll('#ignicao .gira').forEach(g => g.style.transform = 'rotate(' + graus + 'deg)');
  $('luz').style.strokeDashoffset = 333 - 333 * graus / 360;
  $('luz').style.opacity = graus > 1 ? 1 : 0;
}
// depois que liga, a chave volta um pouco sozinha, como num carro, e dá lugar ao sensor
const POSICAO_LIGADO = 45;
let cena = [];
function cancelaCena() {
  cena.forEach(clearTimeout);
  cena = [];
  $('pista').classList.remove('partindo');
}
function terminaPartida() {
  cancelaCena();
  $('pista').classList.add('partindo');
  $('ignicao').className = 'saindo tremendo';
  cena = [
    setTimeout(() => { $('ignicao').className = 'saindo'; giraChave(POSICAO_LIGADO); }, 380),
    setTimeout(() => $('ignicao').classList.add('some'), 800),
    setTimeout(() => { $('pista').classList.remove('partindo'); $('ignicao').className = ''; }, 1030),
  ];
}
function anguloDoDedo(e) {
  const r = $('ignicao').getBoundingClientRect();
  // o centro do cilindro fica um pouco abaixo do meio do desenho
  return Math.atan2(e.clientX - r.left - r.width / 2, r.top + r.height * .57 - e.clientY) * 180 / Math.PI;
}
function pedeGiro() {
  const i = $('ignicao');
  i.classList.remove('dica');
  void i.offsetWidth;                // reinicia a animação
  i.classList.add('dica');
}
$('ignicao').addEventListener('pointerdown', e => {
  if (giro || chave || $('ignicao').classList.contains('ligando')) return;
  const r = $('ignicao').getBoundingClientRect();
  giro = {dedo: e.pointerId, x: e.clientX, angulo: anguloDoDedo(e), largura: r.width, graus: 0, passo: 0};
  $('ignicao').setPointerCapture(e.pointerId);
  $('ignicao').className = 'girando';
});
$('ignicao').addEventListener('pointermove', e => {
  if (!giro || e.pointerId !== giro.dedo) return;
  // vale girar em volta da chave ou só arrastar o dedo para a direita
  let volta = anguloDoDedo(e) - giro.angulo;
  volta = ((volta + 540) % 360) - 180;
  const arrasto = (e.clientX - giro.x) / (giro.largura * .55) * VOLTA;
  const perto = Math.hypot(e.clientX - giro.x, 0) < 4;
  giro.graus = Math.max(0, Math.min(VOLTA, perto ? giro.graus : Math.max(volta, arrasto)));
  const passo = Math.floor(giro.graus / 25);
  if (passo !== giro.passo) { giro.passo = passo; vibra(12); estalo(.28); }   // estalos da chave
  giraChave(giro.graus || .01);
  if (giro.graus >= VOLTA - 6) { giro = null; liga(); }
});
function soltaChave(e) {
  if (!giro || e.pointerId !== giro.dedo) return;
  const quase = giro.graus;
  giraChave(0);
  $('ignicao').className = '';
  if (quase < 10) pedeGiro();
}
$('ignicao').addEventListener('pointerup', soltaChave);
$('ignicao').addEventListener('pointercancel', soltaChave);
$('ignicao').addEventListener('keydown', e => {
  if ((e.key === 'Enter' || e.key === ' ') && !e.repeat) { e.preventDefault(); liga(); }
});

// ---------- estados ----------
function desligado(mensagem) {
  chave = null;
  solta.forEach(f => f());
  cancelaCena();
  document.body.dataset.estado = semContato ? 'sem' : 'desligado';
  texto($('estado'), mensagem);
  giraChave(0);
  $('ignicao').className = '';
  $('centralizar').disabled = true;
  document.querySelectorAll('.area').forEach(a => a.classList.remove('vivo'));
  mostraBloqueio(false);
  if (semContato) mostraSensor('Sem contato', '', 'Entre no Wi-Fi MiniBaja', false);
  else mostraSensor('Parado', '', 'Gire a chave para dar partida', false);
  leitura = {ativo: false, dist: -1};
  pintaLeque();
}
function ligadoNaTela() {
  document.body.dataset.estado = 'ligado';
  texto($('estado'), 'Pronto para dirigir');
  document.querySelectorAll('.area').forEach(a => a.classList.add('vivo'));
}

function mostraResposta(j) {
  texto($('estado'), !j.temDirecao ? 'Pronto para dirigir' :
    j.direcao === 0 && !ajustes.temChave ? 'Rodas retas? Centralizar' : textosDirecao[j.direcao]);
  $('centralizar').disabled = !(j.temDirecao && j.direcao === 0);
  const longe = j.dist < 0;
  const grande = longe ? 'Livre' : String(Math.round(j.dist / 10));
  const un = longe ? '' : 'cm';
  if (j.sensor === 0) mostraSensor('Sem sensor', '', 'Bloqueio desativado', false);
  else if (j.sensor === 3) mostraSensor('Sem leitura', '', 'Confira o sensor. Só a ré anda', true);
  else if (j.sensor === 2) mostraSensor(grande, un, 'Obstáculo. Só a ré anda', true);
  else if (j.trava) mostraSensor(grande, un, 'Solte o acelerador', true);
  else mostraSensor(grande, un, longe ? 'Nada no alcance' : 'Distância à frente', false);
  mostraBloqueio(j.sensor === 2 || j.sensor === 3 || j.trava);
  leitura = {ativo: j.sensor === 1 || j.sensor === 2, dist: j.dist};
  pintaLeque();
  mostraBateria(j.bat);
}

// ---------- bateria ----------
// texto da ESP: "mV,carga,situacao". Carga -1: ainda sem estimativa. Situação 1 fraca, 2 carregando.
function mostraBateria(t) {
  const b = $('bateria');
  if (typeof t !== 'string') return;
  if (!t) { b.hidden = true; return; }
  const [mv, pct, sit] = t.split(',').map(Number);
  if (!(mv > 0)) { b.hidden = true; return; }
  b.hidden = false;
  const v = (mv / 1000).toFixed(1).replace('.', ',') + ' V';
  const p = pct >= 0 ? pct + '%' : '';
  texto($('batPct'), sit === 2 ? 'Carga' : p || v);
  texto($('batV'), sit === 2 || p ? v : '');
  $('nivel').setAttribute('width', pct > 0 ? Math.max(1.5, 22 * pct / 100).toFixed(1) : 0);
  b.classList.toggle('fraca', sit === 1);
  b.classList.toggle('carga', sit === 2);
  b.setAttribute('aria-label', sit === 2 ? `Bateria carregando, ${v}` :
    `Bateria ${p ? p + ', ' : ''}${v}${sit === 1 ? ', fraca' : ''}`);
}

// ---------- conversa com a ESP ----------
async function envia(url, prazo = 400) {
  const corte = new AbortController();
  const t = setTimeout(() => corte.abort(), prazo);
  try {
    const r = await fetch(url, {method: 'POST', cache: 'no-store', signal: corte.signal});
    if (!r.ok) throw Object.assign(new Error('http'), {codigo: r.status});
    return await r.text();
  } finally {
    clearTimeout(t);
  }
}

let ajustesLidos = false;
async function leAjustes() {
  try {
    ajustes = JSON.parse(await envia('/ajustes', 1500));
    ajustesLidos = true;
    aplicaAjustes();
  } catch (e) {}
}

let tentativa = 0;   // muda a cada Parar, para cancelar um "ligar" que ainda não voltou
async function liga() {
  const minha = ++tentativa;
  solta.forEach(f => f());
  $('ignicao').className = 'ligando';
  giraChave(VOLTA);
  vibra([30, 40, 30, 40, 130]);      // motor de partida
  iniciaSomPartida();
  try {
    const nova = await envia('/ligar', 1000);
    if (minha !== tentativa) {       // apertaram Parar no meio do caminho
      fetch('/parar', {method: 'POST', keepalive: true}).catch(() => {});
      return;
    }
    chave = nova;
    ultimaResposta = performance.now();
    semContato = false;
    ligadoNaTela();
    terminaPartida();
    somPegou();
  } catch (e) {
    if (minha === tentativa) calaSom();
    if (minha === tentativa) desligado(e.codigo === 409 ? 'Já estava ligado. Aperte Parar' : 'Não ligou. Tente de novo');
  }
}

function parar() {
  tentativa++;
  calaSom();
  desligado('Desligado');
  fetch('/parar', {method: 'POST', keepalive: true}).catch(() => {});
}
function tocaParar() {
  const estavaLigado = !!chave;
  vibra(45);
  parar();
  if (estavaLigado) estalo(.55);     // a chave voltando
}
$('parar').addEventListener('pointerdown', tocaParar);
$('parar').addEventListener('click', e => { if (e.detail === 0) tocaParar(); });  // teclado

$('centralizar').onclick = () => {
  if (chave) envia('/centralizar?k=' + chave).catch(() => {});
};

setInterval(async () => {
  if (!chave) return;
  if (performance.now() - ultimaResposta > SEM_RESPOSTA_MS) {
    // a ESP já parou sozinha por falta de sinal. A tela acompanha.
    vibra([200, 80, 200]);
    parar();
    texto($('estado'), 'Sinal perdido. O baja parou');
    return;
  }
  if (ocupado) return;
  ocupado = true;
  const minha = chave;
  try {
    const j = JSON.parse(await envia(`/comando?k=${minha}&v=${tracao}&s=${direcao}`));
    if (chave !== minha) return;
    ultimaResposta = performance.now();
    if (!j.ligado) { calaSom(); desligado('O baja parou'); }
    else mostraResposta(j);
  } catch (e) {
    // o aviso aparece se passar do prazo
  } finally {
    ocupado = false;
  }
}, 100);

// ---------- piscas ----------
const pisca = {e: false, d: false, f: false};
let versaoPisca = 0, relogioPisca = null;
const calmo = matchMedia('(prefers-reduced-motion: reduce)');

function mostraPisca(e, d, f) {
  pisca.e = e;
  pisca.d = d;
  pisca.f = f;
  $('carro').classList.toggle('fa', f);
  $('modo').disabled = !f;
  for (const [id, ativo] of [['piscaE', e && !d], ['piscaD', d && !e], ['alerta', e && d], ['farol', f]]) {
    $(id).classList.toggle('ativo', ativo);
    $(id).setAttribute('aria-pressed', ativo);
  }
  $('carro').classList.toggle('pe', e);
  $('carro').classList.toggle('pd', d);
  // um relógio só, para setas e lanternas piscarem juntas como no baja
  if ((e || d) && !relogioPisca) {
    document.body.classList.remove('apagado');
    relogioPisca = setInterval(() => { if (!calmo.matches) document.body.classList.toggle('apagado'); }, 400);
  } else if (!e && !d && relogioPisca) {
    clearInterval(relogioPisca);
    relogioPisca = null;
    document.body.classList.remove('apagado');
  }
}

async function atualizaPisca(consulta) {
  const versao = consulta ? ++versaoPisca : versaoPisca;
  try {
    const r = await envia('/pisca' + consulta, consulta ? 600 : 1200);
    if (!consulta) {
      falhas = 0;
      if (semContato) {
        semContato = false;
        if (!chave) desligado('Desligado');
      }
      if (!ajustesLidos) leAjustes();
    }
    const barra = r.indexOf('|');
    if (barra >= 0) mostraBateria(r.slice(barra + 1));
    if (versao !== versaoPisca) return;   // chegou uma resposta antiga
    mostraPisca(r[0] === '1', r[1] === '1', r[2] === '1');
  } catch (e) {
    if (consulta) texto($('estado'), 'Pisca sem resposta');
    else if (!chave && ++falhas >= 2 && !semContato) {
      semContato = true;
      desligado('Sem contato com o baja');
    }
  }
}
// pointerdown funciona mesmo com outro dedo no acelerador
function aoTocar(id, acao) {
  $(id).addEventListener('pointerdown', () => { vibra(15); acao(); });
  $(id).addEventListener('click', e => { if (e.detail === 0) acao(); });  // teclado
}
// cada botão liga só o seu modo; tocar de novo desliga
aoTocar('piscaE', () => atualizaPisca(pisca.e && !pisca.d ? '?e=0&d=0' : '?e=1&d=0'));
aoTocar('piscaD', () => atualizaPisca(pisca.d && !pisca.e ? '?e=0&d=0' : '?e=0&d=1'));
aoTocar('alerta', () => atualizaPisca(pisca.e && pisca.d ? '?e=0&d=0' : '?e=1&d=1'));
aoTocar('farol', () => atualizaPisca(pisca.f ? '?f=0' : '?f=1'));
aoTocar('modo', () => { if (pisca.f) atualizaPisca('?m=1'); });

// ---------- tela cheia e saída ----------
const raiz = document.documentElement;
const comoApp = navigator.standalone === true || matchMedia('(display-mode: standalone), (display-mode: fullscreen)').matches;
function mostraBotaoCheia() {
  $('cheia').hidden = comoApp || !raiz.requestFullscreen || !!document.fullscreenElement;
}
$('cheia').onclick = async () => {
  try {
    await raiz.requestFullscreen({navigationUI: 'hide'});
    await screen.orientation.lock('landscape');
  } catch (e) { /* alguns navegadores não deixam travar a rotação */ }
};
document.addEventListener('fullscreenchange', mostraBotaoCheia);
mostraBotaoCheia();
document.addEventListener('contextmenu', e => e.preventDefault());
document.addEventListener('visibilitychange', () => { if (document.hidden) parar(); });
window.addEventListener('pagehide', parar);

aplicaAjustes();
leAjustes();
atualizaPisca('');
setInterval(() => { if (!document.hidden) atualizaPisca(''); }, 2000);
</script>
</body>
</html>
)HTML";
