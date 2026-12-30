"""Un dibujo por producto: los azulejos de la portada.

Cada dibujo es el interior de un SVG de 48x48. Las clases dan el color de la loza
(ver .azulejo en docs/estilos.css): a amarillo, n naranja, v verde, l azul claro,
c cobalto, g gris, r rosa, t tinto, b blanco. El contorno es siempre cobalto.
"""

DIBUJOS = {
    "yogur": '<path d="M31 11 38 3"/><path class="b" d="M12 16h24l-3 25H15z"/><path class="n" d="M13 24h22l-1.2 10H14.2z"/><path class="a" d="M10 11h28v5H10z"/>',
    "helados": '<path class="a" d="M21 34h6v7a3 3 0 0 1-6 0z"/><path class="b" d="M14 17a10 10 0 0 1 20 0v18H14z"/><path class="n" d="M14 17a10 10 0 0 1 20 0v7c-2 4-4 0-6.5 2s-4.5 3-6.5 0-5 2-7-2z"/>',
    "embutido ibérico": '<path d="M10 38 5 43M38 10l5-5"/><path class="t" d="M9 29 29 9a7 7 0 0 1 10 10L19 39A7 7 0 0 1 9 29z"/><circle class="b" cx="17" cy="31" r="1.8"/><circle class="b" cx="22" cy="23" r="1.8"/><circle class="b" cx="28" cy="25" r="1.8"/><circle class="b" cx="31" cy="15" r="1.8"/>',
    "carne de cerdo": '<path class="r" d="M12 18 9 7l10 5M36 18l3-11-10 5"/><circle class="r" cx="24" cy="25" r="15"/><ellipse class="n" cx="24" cy="30" rx="7" ry="5"/><path d="M21.5 29v2M26.5 29v2M17 21v1M31 21v1"/>',
    "verdura congelada": '<path class="v" d="M19 19c-5-2-6-8-5-13 4 1 6 4 7 7 2-3 5-5 9-4 0 5-3 9-8 10z"/><path class="n" d="M15 20c4-3 9-2 11 2L10 43z"/><path d="M37 21v18M29.2 25.5l15.6 9M29.2 34.5l15.6-9"/>',
    "leche de cabra en polvo": '<path class="b" d="M10 14h28v28H10z"/><path class="l" d="M8 7h32v7H8z"/><path d="M21.5 24c.5-3-1-6-4.5-6M26.5 24c-.5-3 1-6 4.5-6M22.5 38l1.5 2.5 1.5-2.5"/><path class="a" d="M19.5 24h9l-2 11c-.6 3-4.4 3-5 0z"/><path d="M19 27l-4 1M29 27l4 1M22 29v.5M26 29v.5"/>',
    "vino": '<path class="b" d="M13 6h22c0 13-3 20-11 20S13 19 13 6z"/><path class="t" d="M13.7 14h20.6C33 22 30 26 24 26s-9-4-10.3-12z"/><path d="M24 26v15M15 42h18"/>',
    "agua mineral": '<path class="l" d="M11 43V22c0-6 7-5 7-11h12c0 6 7 5 7 11v21z"/><path class="c" d="M17 5h14v6H17z"/><path class="b" d="M11 25h26v11H11z"/><path d="M16 31c3-3 5 2 8 0s5-3 8 0"/>',
    "piensos": '<path class="b" d="M14 6h20l-3 7H17z"/><path class="a" d="M14 13c-5 9-5 20-2 30h24c3-10 3-21-2-30z"/><path d="M24 39V20"/><path class="v" d="M24 26c-5 0-6-3-6-6 5 0 6 3 6 6zM24 26c5 0 6-3 6-6-5 0-6 3-6 6zM24 34c-5 0-6-3-6-6 5 0 6 3 6 6zM24 34c5 0 6-3 6-6-5 0-6 3-6 6z"/>',
    "aceite de oliva": '<path class="a" d="M9 43V22l4-5V6h7v11l4 5v21z"/><path class="b" d="M9 26h15v9H9z"/><path d="M36 25c0-6 2-10 6-12"/><path class="v" d="M42 13c-1 5-5 6-9 5 1-5 5-7 9-5z"/><ellipse class="v" cx="35" cy="34" rx="6" ry="8.5"/>',
    "pistachos": '<g transform="rotate(32 24 24)"><ellipse class="a" cx="24" cy="25" rx="13" ry="17"/><path class="v" d="M24 9c7 7 7 25 0 32-7-7-7-25 0-32z"/></g>',
    "cerámica": '<path class="b" d="M17 5h14v7c0 4 8 7 8 16 0 8-5 14-9 14H18c-4 0-9-6-9-14 0-9 8-12 8-16z"/><path class="l" d="M10 22h28c1.4 4 1.4 8 0 12H10c-1.4-4-1.4-8 0-12z"/><path class="a" d="m24 23.5 4.5 4.5-4.5 4.5-4.5-4.5z"/><path d="M13 28h2.5M32.5 28H35M17 12h14"/>',
    "ladrillos": '<path class="n" d="M5 27h18v13H5zM25 27h18v13H25zM15 11h18v13H15z"/><path d="M10 33.5h2M16 33.5h2M30 33.5h2M36 33.5h2M20 17.5h2M26 17.5h2"/>',
    "áridos y hormigón": '<path class="g" d="M4 41 19 14l9 13 5-6 11 20z"/><path class="b" d="m14 36 3-4 4 2-1 4zM27 37l3-4 5 1-1 4zM18 25l2-3 3 2-1 3z"/>',
    "prefabricados de hormigón": '<path class="g" d="M17 10h18c7 0 7 28 0 28H17"/><ellipse class="b" cx="17" cy="24" rx="9" ry="14"/><ellipse class="l" cx="17" cy="24" rx="5" ry="9"/>',
    "ventanas": '<path class="b" d="M7 6h34v36H7z"/><path class="l" d="M12 11h10v26H12zM26 11h10v26H26z"/><path d="m14 20 5-6M28 20l5-6M24 6v36M24 25h-3"/>',
    "perfiles de aluminio": '<path class="g" d="M8 7h32v9H28v6h12v19H8V22h12v-6H8z"/><path class="b" d="M14 28h20v7H14z"/>',
    "aluminio lacado": '<path class="a" d="M8 9h9v31H8z"/><path class="n" d="M19.5 9h9v31h-9z"/><path class="l" d="M31 9h9v31h-9z"/><path d="M12.5 9v31M24 9v31M35.5 9v31"/>',
    "forja": '<path class="g" d="M5 19h34c0 6-5 9-12 10v5l6 7H14l6-7v-5C11 29 6 25 5 19z"/><path class="n" d="m14 13 13-5 1.5 4-13 5z"/><path d="M33 13l3-3M37 15l5-1M34 8l1-4"/>',
    "maquinaria ferroviaria": '<path d="M17 8l7-5 7 5M15 37 9 45M33 37l6 8M12 41h24"/><path class="n" d="M14 8h20a4 4 0 0 1 4 4v21a4 4 0 0 1-4 4H14a4 4 0 0 1-4-4V12a4 4 0 0 1 4-4z"/><path class="l" d="M15 13h18v10H15z"/><circle class="a" cx="16.5" cy="30" r="2.5"/><circle class="a" cx="31.5" cy="30" r="2.5"/>',
    "carrocerías": '<path class="b" d="M3 11h26v24H3z"/><path class="n" d="M29 18h8l8 9v8H29z"/><path class="l" d="M32.5 21.5h3.5l4.5 5.5h-8z"/><circle class="g" cx="12" cy="36" r="4.5"/><circle class="g" cx="36" cy="36" r="4.5"/>',
    "contenedores IBC": '<path class="c" d="M20 5h8v5h-8z"/><path class="b" d="M8 10h32v28H8z"/><path class="l" d="M8 19h32v19H8z"/><path d="M16 10v28M24 10v28M32 10v28M8 19h32M8 28.5h32"/><path class="a" d="M6 38h36v5H6z"/>',
    "vitamina E": '<g transform="rotate(-35 24 24)"><path class="b" d="M24 14h-8a10 10 0 0 0 0 20h8z"/><path class="a" d="M24 14h8a10 10 0 0 1 0 20h-8z"/></g><path d="M43 34h-6v9h6M37 38.5h5"/>',
    "muebles de oficina": '<path class="n" d="M15 5h18v16H15z"/><path class="n" d="M11 25h26v6H11z"/><path d="M24 21v4M24 31v13M12 43l12-6 12 6"/>',
    "piscinas": '<path class="l" d="M4 24h40v17H4z"/><path d="M15 32V11a4.5 4.5 0 0 1 9 0M27 32V11a4.5 4.5 0 0 1 9 0M15 16h12M15 23h12"/><path d="M4 36c4-3 6 2 10 0s6-2 10 0 6 2 10 0 6-2 10 0"/>',
}
