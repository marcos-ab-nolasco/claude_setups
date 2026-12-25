# Higgsfield: foto que vira 3D, fundo e produto na mão

O Higgsfield reúne geradores de imagem, vídeo e 3D num lugar só. **É opcional e pago à parte:** a pessoa assina lá e cada geração gasta créditos dela. Tudo que é essencial nesta skill funciona só com o Blender.

## Quando vale
| Situação | Use |
|---|---|
| Forma orgânica que ninguém desenha por medida: tênis, boneco, comida, estofado | foto → 3D |
| Cenário de verdade atrás do produto: mesa de mármore, praia, cozinha | vídeo de fundo parado, e o produto em 3D por cima (`video-real.md`) |
| Produto na mão de alguém, vestido, sendo usado | o render como primeira imagem de um vídeo |
| Referência de estilo antes de modelar | imagem |

**Quando não vale:** produto com logo, rótulo, número ou tela. O gerador inventa letra e muda a forma entre um quadro e outro. Esses saem do Blender.

## Ligar ao Claude
1. Ter conta no higgsfield.ai com plano ativo.
2. No Claude (site ou aplicativo): Configurações → Conectores → Adicionar conector personalizado → `https://mcp.higgsfield.ai/mcp` → Conectar, e entrar com a conta.
3. Quem usa o Claude Code com a mesma conta costuma ver o conector lá também. Se não aparecer, o Higgsfield tem um programa próprio de terminal; siga a página de ajuda deles.

Você, Claude, nunca pede nem digita a senha ou a chave: a pessoa entra sozinha.

## Antes de gastar
1. **Liste os modelos** disponíveis e leia o que cada um aceita: nomes e preços mudam.
2. **Cote sempre.** No 3D, peça com `get_cost: true`; em imagem e vídeo há ferramentas só de estimativa.
3. **Diga o preço e espere o sim.** Uma geração por vez; não repita para "ver se melhora" sem avisar.
4. **Escolha o modelo pelo nome.** No automático, ele pode escolher um muito mais caro.

Ordem de grandeza medida em dezembro de 2026, em créditos: imagem 1 a 2; vídeo de 3 a 5 s de 8 a 12 nos modelos médios e até 60 ou mais nos de topo; 3D de 1 (rápido) a 45 (com material completo).

## Foto → 3D
1. **A foto decide o resultado.** Produto inteiro, de três quartos, luz suave, fundo liso, sem mão, sem sombra dura, sem corte na borda. Se a foto é ruim, faça antes uma imagem limpa do mesmo produto.
2. **Mais de uma vista** (frente, lado, costas) quando o modelo aceitar.
3. Para testar a forma, o modelo rápido e barato. Para valer, um com material completo (PBR) e sem esqueleto de boneco.
4. Baixe o arquivo em GLB, com o sim da pessoa, e arrume:
   ```
   node 3d.mjs importa baixado.glb --tam 290 --faces 80000 --nome tenis
   node 3d.mjs voltas modelos/tenis.glb
   ```
   `--tam` é a maior medida real do produto, em mm. Nasceu deitado? `--gira 90,0,0`.
5. **O que sempre volta errado:** letra e logo derretidos, fundo inventado, lado de trás chutado, simetria torta. Apague o logo da textura e ponha o de verdade por cima com `texto`, `arte_na_face` ou `rotulo`.
6. Comece o filme dele: `node 3d.mjs novo tenis --de modelos/tenis.glb --tam 290`.

## Render → vídeo com gente
1. Renderize o produto parado, no ângulo certo: `fotos nome --t 8 --largura 1920 --colunas 1`.
2. Monte a primeira imagem da cena com o produto no lugar (edição de imagem com o render como referência). Confira o logo com zoom.
3. Use essa imagem como **`start_image`** no gerador de vídeo, com 3 a 5 segundos e um movimento só: "a mão gira o frasco devagar, câmera parada".
4. Confira o logo no primeiro, no do meio e no último quadro. Derreteu? Corte antes, ou volte ao 3D.

## Escrever o pedido de um vídeo com gente
Só com pessoa adulta que autorizou o uso da imagem ou personagem fictício, e o resultado é identificado como feito com IA.

1. **Referência:** a imagem é o primeiro quadro. Liste o que não muda (rosto, luz, fundo, câmera) e a **única** coisa que muda.
2. **Tempo:** uma ação por faixa de segundos ("0–3 s: ...; 3–5 s: ...").
3. **Câmera e física** em blocos próprios; proibições curtas no fim; som à parte.
4. **Corte escondido:** a mão, um objeto ou alguém passando cobre a lente inteira. Gere **dois clipes**, um que termina coberto e outro que começa coberto, e emende no quadro coberto. É mais seguro que pedir o corte ao gerador. Confira que cenário, luz e câmera são os mesmos dos dois lados.

## Fundo parado para receber o 3D
Peça assim, em inglês, que os modelos seguem melhor:
> Locked-off tripod shot, the camera never moves, no zoom, no pan, no cuts. Empty dark walnut table by a window, soft morning light from the left, nothing on the table, shallow background.

Câmera parada é obrigatória: é ela que deixa o produto grudado na mesa.

<!-- rev 8129282ff4 -->
