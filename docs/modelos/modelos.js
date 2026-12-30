// Os modelos que aparecem no site. Igual ao que existe em cada servidor de origem.
// quem: ler (todos veem, só a equipe escreve) | falar | cliente | vip | equipe. Canal: [nome, para que serve, exceção de escrita]. Voz começa com "voz:".
window.CONVITE = 'https://discord.gg/34k8ht4ccN';
window.MODELOS = [
  { id: 'otimizacao', icone: '🖥️', nome: 'Otimização', loja: 'Sua Loja de Otimização', cor: '#5aa0ff', escuro: '#0a1838', forte: '#2563eb',
    frase: 'Para quem otimiza PC, formata ou vende painel.',
    cargos: [['👑 Dono', '#f0b232', 'dono'], ['🛡️ Gerente', '#e74c3c', 'equipe'], ['🛠️ Otimizador', '#3498db', 'equipe'], ['🎧 Suporte', '#1abc9c', 'equipe'], ['💎 Cliente VIP', '#a765c4', 'vip'], ['✅ Cliente', '#2ecc71', 'cliente'], ['🤝 Parceiro', '#e67e22', ''], ['🔔 Avisos', '#8a9aa3', '']],
    cats: [
      ['✦ COMECE AQUI', 'ler', [['👋・boas-vindas', 'A primeira tela de quem entra. O Discord já avisa aqui quando chega alguém novo.'], ['📕・regras', 'As regras do seu servidor.'], ['📢・avisos', 'Novidades e recados da loja.'], ['🎁・sorteios', 'Sorteios abertos e resultados.']]],
      ['✦ LOJA', 'ler', [['🚀・otimização-completa', 'Seu serviço principal, com o que está incluso.'], ['🎮・otimização-por-jogo', 'Ajuste feito para um jogo só.'], ['💿・formatação', 'Windows instalado do zero.'], ['🖥️・painéis', 'Os programas que você vende.'], ['💸・tabela-de-preços', 'Todos os valores em um lugar só.'], ['🛒・como-comprar', 'O passo a passo da compra.']]],
      ['✦ ATENDIMENTO', 'ler', [['🎫・abrir-ticket', 'Onde o cliente chama para comprar ou tirar dúvida.'], ['❓・perguntas-frequentes', 'As respostas que você repete todo dia.'], ['voz:⏳ Sala de Espera', 'O cliente entra e espera a vez dele.'], ['voz:🔧 Otimizando', 'Só a equipe entra e puxa o cliente para cá.', 'equipe']]],
      ['✦ RESULTADOS', 'ler', [['📊・antes-e-depois', 'Prints dos PCs que você já otimizou.'], ['📈・testes-de-fps', 'Os seus testes, jogo por jogo.'], ['⭐・avaliações', 'Todo mundo lê, mas só quem é cliente escreve.', 'cliente']]],
      ['✦ GRÁTIS', 'ler', [['📚・tutoriais', 'Dicas que trazem gente nova.'], ['📂・downloads', 'Arquivos grátis para a comunidade.'], ['🖼️・wallpapers', 'Papéis de parede para baixar.'], ['🎯・configs-de-jogos', 'Configurações prontas por jogo.']]],
      ['✦ COMUNIDADE', 'falar', [['💬・chat-geral', 'Conversa livre.'], ['💻・mostre-seu-setup', 'Foto do setup de cada um.'], ['🎬・clipes', 'As melhores jogadas.'], ['👥・procurando-time', 'Para achar gente para jogar.'], ['voz:🔊 Bate-papo', 'Sala aberta.'], ['voz:🎮 Jogando 1', 'Sala para jogar.'], ['voz:🎮 Jogando 2', 'Sala para jogar.']]],
      ['✦ ÁREA DO CLIENTE', 'cliente', [['📥・meus-downloads', 'Arquivos só para quem comprou.'], ['🆘・ajuda-pós-venda', 'Suporte depois da compra.'], ['🎓・cuide-do-seu-pc', 'Dicas para manter o PC bom.']]],
      ['✦ ÁREA VIP', 'vip', [['👑・sala-vip', 'Conversa dos clientes VIP.'], ['🧪・novidades-antecipadas', 'O VIP vê primeiro.'], ['voz:💎 Atendimento VIP', 'Sala de voz só do VIP.']]],
      ['✦ EQUIPE', 'equipe', [['📋・pedidos', 'O que está em andamento.'], ['🗂️・fichas-dos-pcs', 'As peças e o que foi feito em cada PC.'], ['💰・financeiro', 'Entradas e saídas.'], ['🧾・registros', 'Histórico do servidor.'], ['voz:🔒 Reunião', 'Voz só da equipe.']]] ] },
  { id: 'digital', icone: '📦', nome: 'Loja digital', loja: 'Sua Loja Digital', cor: '#3ddc97', escuro: '#06261c', forte: '#0f9d63',
    frase: 'Para quem vende assinaturas e arquivos.',
    cargos: [['👑 Direção', '#f0b232', 'dono'], ['🧭 Gerente', '#e74c3c', 'equipe'], ['🎧 Atendente', '#3498db', 'equipe'], ['🏆 Cliente Ouro', '#f1c40f', 'vip'], ['🛍️ Cliente', '#2ecc71', 'cliente'], ['🤝 Parceiro', '#e67e22', ''], ['🔔 Avisar Ofertas', '#8a9aa3', '']],
    cats: [
      ['🌿 BEM-VINDO', 'ler', [['👋┃início', 'O que a loja vende e por onde começar.'], ['📄┃termos-da-loja', 'Troca, reembolso e prazos.'], ['📰┃novidades', 'O que acabou de chegar.'], ['🎉┃sorteios', 'Sorteios abertos e resultados.']]],
      ['🛍️ CATÁLOGO', 'ler', [['🔥┃ofertas', 'Preço especial por tempo limitado.'], ['📦┃arquivos', 'Packs, cursos, presets e downloads.'], ['📺┃assinaturas', 'Os planos mensais que você vende.'], ['🎁┃combos', 'Produtos juntos por um preço só.'], ['🔁┃renovações', 'Como renovar antes de vencer.'], ['🛒┃como-comprar', 'O passo a passo da compra.']]],
      ['🎧 ATENDIMENTO', 'ler', [['🎫┃abrir-ticket', 'Onde o cliente chama a loja.'], ['❓┃perguntas-frequentes', 'As respostas que você repete todo dia.'], ['voz:⏳ Sala de Espera', 'O cliente entra aqui e espera a vez.'], ['voz:🎧 Falando com a loja', 'A equipe puxa o cliente da espera para cá.', 'equipe']]],
      ['💚 CONFIANÇA', 'ler', [['✅┃entregas', 'Os pedidos que você já entregou.'], ['⭐┃avaliações', 'Todo mundo lê, mas só quem é cliente escreve.', 'cliente']]],
      ['☕ CONVERSA', 'falar', [['💬┃bate-papo', 'Conversa livre.'], ['💡┃sugestões', 'O que o povo quer ver na loja.'], ['voz:☕ Café', 'Sala aberta.']]],
      ['🔐 MEUS PEDIDOS', 'cliente', [['📥┃downloads', 'Arquivos só para quem comprou.'], ['🆘┃suporte', 'Ajuda depois da compra.'], ['📌┃como-ativar', 'Como usar o que comprou.']]],
      ['🏆 CLIENTE OURO', 'vip', [['💰┃ofertas-ouro', 'Ofertas que só o Ouro vê.'], ['🗳️┃próximo-produto', 'O Ouro ajuda a escolher o que chega.']]],
      ['🗄️ ADMINISTRAÇÃO', 'equipe', [['📋┃pedidos', 'O que está em andamento.'], ['📦┃controle-de-estoque', 'O que entrou e o que acabou.'], ['💵┃financeiro', 'Entradas e saídas.'], ['🧾┃registros', 'Histórico do servidor.'], ['voz:🔒 Equipe', 'Voz só da equipe.']]] ] },
  { id: 'estudio', icone: '🎨', nome: 'Estúdio', loja: 'Seu Estúdio', cor: '#ff8a5c', escuro: '#331208', forte: '#e2511c',
    frase: 'Para design, edição, sites e outros serviços.',
    cargos: [['👑 Direção', '#f0b232', 'dono'], ['🧭 Produção', '#e74c3c', 'equipe'], ['🎨 Criador', '#3498db', 'equipe'], ['💎 Cliente Fixo', '#a765c4', 'vip'], ['🤍 Cliente', '#2ecc71', 'cliente'], ['🖌️ Artista Parceiro', '#e67e22', ''], ['🔔 Avisar Vagas', '#8a9aa3', '']],
    cats: [
      ['╭ estúdio', 'ler', [['👋┊bem-vindo', 'O que o estúdio faz.'], ['📖┊regras', 'As regras do servidor.'], ['📅┊agenda', 'Vagas abertas e fila de pedidos.'], ['📣┊novidades', 'Recados e lançamentos.']]],
      ['├ portfólio', 'ler', [['🎨┊logos-e-artes', 'Seus trabalhos de design.'], ['🎬┊vídeos-e-edição', 'Seus trabalhos de edição.'], ['📱┊posts-e-capas', 'Artes para redes sociais.'], ['🌐┊sites', 'Os sites que você já fez.'], ['✨┊antes-e-depois', 'Como chegou e como ficou.'], ['🧩┊outros-serviços', 'O que mais você entrega.']]],
      ['├ contrate', 'ler', [['💼┊serviços-e-valores', 'A sua tabela.'], ['📝┊pedir-orçamento', 'Onde o cliente conta a ideia. Aqui todo mundo escreve.', 'falar'], ['🔁┊como-trabalhamos', 'Etapas, prazos e alterações.'], ['❓┊dúvidas-comuns', 'As respostas que você repete todo dia.'], ['voz:⏳ Sala de Espera', 'O cliente entra aqui e espera a vez.'], ['voz:🎙️ Reunião', 'A equipe puxa o cliente da espera para cá.', 'equipe']]],
      ['├ resultados', 'ler', [['✅┊trabalhos-entregues', 'Os projetos que você já finalizou.'], ['💌┊depoimentos', 'Todo mundo lê, mas só quem é cliente escreve.', 'cliente']]],
      ['├ comunidade', 'falar', [['💬┊conversa', 'Conversa livre.'], ['🖌️┊mostre-seu-trabalho', 'Para trocar ideia e receber dica.'], ['🔗┊referências', 'Links que inspiram.'], ['voz:🔊 Criando Junto', 'Sala aberta.']]],
      ['├ clientes', 'cliente', [['📎┊envio-de-materiais', 'Onde o cliente manda textos, fotos e arquivos.'], ['👀┊prévias-e-ajustes', 'O cliente vê e pede mudanças.'], ['🎁┊arquivos-finais', 'O trabalho pronto para baixar.']]],
      ['├ clientes fixos', 'vip', [['⏩┊prioridade', 'Pedidos que passam na frente.'], ['🗓️┊planejamento-do-mês', 'As entregas combinadas.']]],
      ['╰ produção', 'equipe', [['📥┊novos-pedidos', 'Chegaram e ninguém pegou.'], ['⏳┊em-andamento', 'Quem está fazendo o quê.'], ['💰┊financeiro', 'Entradas e saídas.'], ['🧾┊registros', 'Histórico do servidor.'], ['voz:🔒 Equipe', 'Voz só da equipe.']]] ] },
];
