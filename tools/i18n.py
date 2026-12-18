# Gera en.html e es.html a partir do index.html (português).
# Uso: python3 tools/i18n.py
# Cada texto em português precisa existir no index.html; se não existir, o script para e avisa.
import html, re, sys, pathlib

ROOT = pathlib.Path(__file__).resolve().parent.parent
PAGES = {'index': (ROOT / 'index.html').read_text(encoding='utf-8'),
         'sobre': (ROOT / 'sobre.html').read_text(encoding='utf-8')}

# ---------------------------------------------------------------------------
# Textos soltos da página: (português, inglês, espanhol), no HTML como está no arquivo
# ---------------------------------------------------------------------------
T = [
 # página Sobre e home
 ('<div class="ola">Redatora Sênior</div>', '<div class="ola">Senior Copywriter</div>', '<div class="ola">Redactora Senior</div>'),
 ('<p>Desde 2021 escrevo campanhas, CRM, branding e conteúdo pra marcas grandes. Sou formada em Marketing, especialista em Neurociência do Consumidor e médica veterinária.</p>',
  '<p>Since 2021 I’ve been writing campaigns, CRM, branding and content for big brands. I have a degree in Marketing, a specialization in Consumer Neuroscience and a background in Veterinary Medicine.</p>',
  '<p>Desde 2021 escribo campañas, CRM, branding y contenido para grandes marcas. Soy graduada en Marketing, especialista en Neurociencia del Consumidor y médica veterinaria.</p>'),
 ('<title>Sobre | Gabriela Cunha</title>', '<title>About | Gabriela Cunha</title>', '<title>Sobre mí | Gabriela Cunha</title>'),
 ('<span class="label">Trajetória</span>', '<span class="label">Background</span>', '<span class="label">Trayectoria</span>'),
 ('<h1>Experiência e formação</h1>', '<h1>Experience and education</h1>', '<h1>Experiencia y formación</h1>'),
 ('<h2>Prazer, <em>Gabriela</em>.</h2>', '<h2>Nice to meet you, I’m <em>Gabriela</em>.</h2>', '<h2>Un gusto, soy <em>Gabriela</em>.</h2>'),
 ('<p>Fora do trabalho, gosto de passar um tempo longe das telas. Corro provas de rua, faço canicross com o Mike, meu cachorro, e estou estudando adestramento, que virou mais um jeito de ficar com ele. Em casa ainda tem a Jinx, o Will e o Boris, e sempre um livro por perto pra fechar o dia.</p>',
  '<p>Outside of work, I like spending time away from screens. I run road races, do canicross with Mike, my dog, and I’m studying dog training, which turned into one more way to spend time with him. At home there’s also Jinx, Will and Boris, and there’s always a book nearby to end the day.</p>',
  '<p>Fuera del trabajo, me gusta pasar tiempo lejos de las pantallas. Corro carreras de calle, hago canicross con Mike, mi perro, y estoy estudiando adiestramiento canino, que se volvió otra forma de pasar tiempo con él. En casa también están Jinx, Will y Boris, y siempre hay un libro cerca para cerrar el día.</p>'),
 ('alt="Mike, o cachorro da Gabriela"', 'alt="Mike, Gabriela’s dog"', 'alt="Mike, el perro de Gabriela"'),
 ('alt="Pilha de livros de cabeceira"', 'alt="A stack of bedside books"', 'alt="Una pila de libros de cabecera"'),
 ('alt="Gabriela esquiando na neve"', 'alt="Gabriela skiing in the snow"', 'alt="Gabriela esquiando en la nieve"'),
 ('index.html#projetos">Projetos</a>', 'index.html#projetos">Projects</a>', 'index.html#projetos">Proyectos</a>'),
 ('index.html#escrita">Escrita</a>', 'index.html#escrita">Writing</a>', 'index.html#escrita">Escritura</a>'),
 ('>Sobre</a></li>', '>About</a></li>', '>Sobre mí</a></li>'),
 ('>Mais sobre mim</a>', '>More about me</a>', '>Más sobre mí</a>'),
 ('<span class="label">Sobre mim</span>', '<span class="label">About me</span>', '<span class="label">Sobre mí</span>'),
 ('alt="Gabriela correndo numa prova de rua"', 'alt="Gabriela running a road race"', 'alt="Gabriela corriendo una carrera de calle"'),
 ('alt="Gabriela e o Mike numa trilha"', 'alt="Gabriela and Mike on a trail"', 'alt="Gabriela y Mike en un sendero"'),
 ('alt="Gabriela em viagem, de frente pra um lago entre montanhas"', 'alt="Gabriela traveling, facing a lake between mountains"', 'alt="Gabriela de viaje, frente a un lago entre montañas"'),
 ('<html lang="pt-BR">', '<html lang="en">', '<html lang="es">'),
 ('<title>Gabriela Cunha | Redatora e Brand Strategist</title>', '<title>Gabriela Cunha | Copywriter and Brand Strategist</title>', '<title>Gabriela Cunha | Redactora y Brand Strategist</title>'),
 ('content="Gabriela Cunha, redatora e brand strategist desde 2021. Branding, performance e conteúdo pra marcas como Itaú, Heinz, Zurich, Oracle e L\'Occitane."',
  'content="Gabriela Cunha, copywriter and brand strategist since 2021. Branding, performance and content for brands like Itaú, Heinz, Zurich, Oracle and L\'Occitane."',
  'content="Gabriela Cunha, redactora y brand strategist desde 2021. Branding, performance y contenido para marcas como Itaú, Heinz, Zurich, Oracle y L\'Occitane."'),
 ('aria-label="Abrir menu"', 'aria-label="Open menu"', 'aria-label="Abrir menú"'),
 ('href="#projetos">Projetos</a>', 'href="#projetos">Projects</a>', 'href="#projetos">Proyectos</a>'),
 ('href="#escrita">Escrita</a>', 'href="#escrita">Writing</a>', 'href="#escrita">Escritura</a>'),
 ('href="#contato">Contato</a>', 'href="#contato">Contact</a>', 'href="#contato">Contacto</a>'),
 ('?text=Ol%C3%A1%21+Encontrei+seu+portf%C3%B3lio+e+gostaria+de+conversar.', '?text=Hi%21+I+found+your+portfolio+and+would+like+to+talk.', '?text=%C2%A1Hola%21+Vi+tu+portafolio+y+me+gustar%C3%ADa+conversar.'),
 ('rel="noopener">Vamos conversar</a>', 'rel="noopener">Let\'s talk</a>', 'rel="noopener">Conversemos</a>'),
 ('href="#projetos">Ver projetos</a>', 'href="#projetos">See projects</a>', 'href="#projetos">Ver proyectos</a>'),
 ('alt="Foto de Gabriela Cunha"', 'alt="Photo of Gabriela Cunha"', 'alt="Foto de Gabriela Cunha"'),
 ('<span class="label">Especialidades</span>', '<span class="label">Expertise</span>', '<span class="label">Especialidades</span>'),
 ('<h2>O que eu faço</h2>', '<h2>What I do</h2>', '<h2>Qué hago</h2>'),
 ('<p>Plataformas de marca, naming, identidade verbal, taglines, manifestos, posicionamento, brand guides e conceitos para KVs.</p>',
  '<p>Brand platforms, naming, verbal identity, taglines, manifestos, positioning, brand guides and key visual concepts.</p>',
  '<p>Plataformas de marca, naming, identidad verbal, taglines, manifiestos, posicionamiento, brand guides y conceptos para KVs.</p>'),
 ('<p>Campanhas online e offline, peças always on, réguas de relacionamento e copy pensada pra converter.</p>',
  '<p>Online and offline campaigns, always-on content, CRM journeys and copy built to convert.</p>',
  '<p>Campañas online y offline, piezas always on, flujos de CRM y copy pensado para convertir.</p>'),
 ('<h3>Conteúdo</h3>', '<h3>Content</h3>', '<h3>Contenido</h3>'),
 ('<p>Blogs, landing pages, anúncios, materiais ricos, comunicação institucional e roteiros de vídeo.</p>',
  '<p>Blogs, landing pages, ads, eBooks, corporate communication and video scripts.</p>',
  '<p>Blogs, landing pages, anuncios, materiales ricos, comunicación institucional y guiones de video.</p>'),
 ('<span class="label">Portfólio</span>', '<span class="label">Portfolio</span>', '<span class="label">Portafolio</span>'),
 ('<h2>Projetos em destaque</h2>', '<h2>Featured projects</h2>', '<h2>Proyectos destacados</h2>'),
 ('<p>Clique em um projeto pra ver as peças, o contexto e a ficha técnica.</p>', '<p>Click a project to see the work, the context and the credits.</p>', '<p>Haz clic en un proyecto para ver las piezas, el contexto y la ficha técnica.</p>'),
 ('<span class="hint">Ver projeto ↗</span>', '<span class="hint">View project ↗</span>', '<span class="hint">Ver proyecto ↗</span>'),
 ('<h3>Ecossistema Itaú · B2C e B2B</h3>', '<h3>Itaú ecosystem · B2C and B2B</h3>', '<h3>Ecosistema Itaú · B2C y B2B</h3>'),
 ('<h3>Campanhas institucionais e KVs</h3>', '<h3>Corporate campaigns and KVs</h3>', '<h3>Campañas institucionales y KVs</h3>'),
 ('<h3>Wyden e Estácio</h3>', '<h3>Wyden and Estácio</h3>', '<h3>Wyden y Estácio</h3>'),
 ('<h3>250 anos de Campinas · Personnalité</h3>', '<h3>Campinas 250 years · Personnalité</h3>', '<h3>250 años de Campinas · Personnalité</h3>'),
 ('<h3>45 páginas de destinos de intercâmbio</h3>', '<h3>45 study abroad destination pages</h3>', '<h3>45 páginas de destinos de intercambio</h3>'),
 ('<span class="tag">Campanhas</span>', '<span class="tag">Campaigns</span>', '<span class="tag">Campañas</span>'),
 ('<span class="tag">Divulgação</span>', '<span class="tag">Launch copy</span>', '<span class="tag">Difusión</span>'),
 ('<span class="tag">Identidade verbal</span>', '<span class="tag">Verbal identity</span>', '<span class="tag">Identidad verbal</span>'),
 ('<span class="tag">Conceito</span>', '<span class="tag">Concept</span>', '<span class="tag">Concepto</span>'),
 ('<span class="tag">Institucional</span>', '<span class="tag">Corporate</span>', '<span class="tag">Institucional</span>'),
 ('<span class="tag">Educação</span>', '<span class="tag">Education</span>', '<span class="tag">Educación</span>'),
 ('<span class="tag">Revisão</span>', '<span class="tag">Proofreading</span>', '<span class="tag">Revisión</span>'),
 ('<span class="tag">Experiência</span>', '<span class="tag">Experience</span>', '<span class="tag">Experiencia</span>'),
 ('<span class="tag">Conteúdo</span>', '<span class="tag">Content</span>', '<span class="tag">Contenido</span>'),
 ('<span class="tag">PT / EN</span>', '<span class="tag">PT / EN</span>', '<span class="tag">PT / EN</span>'),
 ('alt="Aplicações da nova identidade visual da TAG"', 'alt="Applications of TAG\'s new visual identity"', 'alt="Aplicaciones de la nueva identidad visual de TAG"'),
 ('alt="Embalagens da linha Teddy Glow"', 'alt="Teddy Glow packaging"', 'alt="Empaques de la línea Teddy Glow"'),
 ('alt="Identidade visual da Zoza"', 'alt="Zoza visual identity"', 'alt="Identidad visual de Zoza"'),
 ('alt="Embalagens da Salted"', 'alt="Salted packaging"', 'alt="Empaques de Salted"'),
 ('alt="Governo do Estado de São Paulo"', 'alt="São Paulo State Government"', 'alt="Gobierno del Estado de São Paulo"'),
 ('alt="Obra da exposição O Voo das Andorinhas"', 'alt="Artwork from the O Voo das Andorinhas exhibition"', 'alt="Obra de la exposición O Voo das Andorinhas"'),
 # experiência (lista no Sobre)
 ('<h3>Experiência</h3>', '<h3>Experience</h3>', '<h3>Experiencia</h3>'),
 ('<h3>Formação</h3>', '<h3>Education</h3>', '<h3>Formación</h3>'),
 ('<span class="xp-y">2026 → atual</span>', '<span class="xp-y">2026 → present</span>', '<span class="xp-y">2026 → actual</span>'),
 ('<span class="xp-y">2022 → atual</span>', '<span class="xp-y">2022 → present</span>', '<span class="xp-y">2022 → actual</span>'),
 ('<small>Redatora Pleno</small>', '<small>Mid-level Copywriter</small>', '<small>Redactora semisenior</small>'),
 ('<small>Redatora</small>', '<small>Copywriter</small>', '<small>Redactora</small>'),
 ('<small>Copywriter e Brand Strategist</small>', '<small>Copywriter and Brand Strategist</small>', '<small>Copywriter y Brand Strategist</small>'),
 ('<strong>Freelas</strong>', '<strong>Freelance</strong>', '<strong>Freelance</strong>'),
 ('<em>BSV e Rillet</em>', '<em>BSV and Rillet</em>', '<em>BSV y Rillet</em>'),
 ('<em>Itaú, Itaú Empresas, Rede e Itaú BBA</em>', '<em>Itaú, Itaú Empresas, Rede and Itaú BBA</em>', '<em>Itaú, Itaú Empresas, Rede e Itaú BBA</em>'.replace(' e Itaú BBA',' y Itaú BBA')),
 ('<em>TAG, Zoza, Teddy Glow e Salted</em>', '<em>TAG, Zoza, Teddy Glow and Salted</em>', '<em>TAG, Zoza, Teddy Glow y Salted</em>'),
 ('<em>Zurich, Oracle e SECOM SP</em>', '<em>Zurich, Oracle and SECOM SP</em>', '<em>Zurich, Oracle y SECOM SP</em>'),
 ('<em>PAIM, Cadastra, L’Occitane, Outpromo, Aconcaia e outros</em>', '<em>PAIM, Cadastra, L’Occitane, Outpromo, Aconcaia and others</em>', '<em>PAIM, Cadastra, L’Occitane, Outpromo, Aconcaia y otros</em>'),
 ('<strong>Marketing</strong><small>Bacharelado</small>', '<strong>Marketing</strong><small>Bachelor’s degree</small>', '<strong>Marketing</strong><small>Licenciatura</small>'),
 ('<strong>Neurociência do Consumidor</strong><small>Especialização</small>', '<strong>Consumer Neuroscience</strong><small>Graduate specialization</small>', '<strong>Neurociencia del Consumidor</strong><small>Especialización</small>'),
 ('<strong>Medicina Veterinária</strong><small>Bacharelado</small>', '<strong>Veterinary Medicine</strong><small>Doctor of Veterinary Medicine</small>', '<strong>Medicina Veterinaria</strong><small>Licenciatura</small>'),
 ('<span class="play">Vídeo</span>', '<span class="play">Video</span>', '<span class="play">Video</span>'),
 # escrita
 ('<span class="label">Na prática</span>', '<span class="label">In practice</span>', '<span class="label">En la práctica</span>'),
 ('<h2>Mais escrita</h2>', '<h2>More writing <small class="lang-note">(in Portuguese)</small></h2>', '<h2>Más escritura <small class="lang-note">(en portugués)</small></h2>'),
 ('data-panel="p-social">Redes sociais</button>', 'data-panel="p-social">Social media</button>', 'data-panel="p-social">Redes sociales</button>'),
 ('data-panel="p-ebook">Materiais ricos</button>', 'data-panel="p-ebook">eBooks</button>', 'data-panel="p-ebook">Materiales ricos</button>'),
 ('<small>Perfumaria</small>', '<small>Perfumery</small>', '<small>Perfumería</small>'),
 ('<small>Arquitetura</small>', '<small>Architecture</small>', '<small>Arquitectura</small>'),
 ('<small>Serviços</small>', '<small>Services</small>', '<small>Servicios</small>'),
 ('<small>Fisioterapia infantil</small>', '<small>Pediatric physiotherapy</small>', '<small>Fisioterapia infantil</small>'),
 ('<small>Estética</small>', '<small>Aesthetics</small>', '<small>Estética</small>'),
 ('<small>Educação</small>', '<small>Education</small>', '<small>Educación</small>'),
 ('<small>Golfleet · Material rico</small>', '<small>Golfleet · eBook</small>', '<small>Golfleet · Material rico</small>'),
 # sobre
 ('<p>Sou do Rio Grande do Sul e escrevo profissionalmente desde 2021. Comecei na <strong>Medicina Veterinária</strong>, migrei pro <strong>Marketing</strong> e me especializei em <strong>Neurociência do Consumidor</strong>.</p>',
  '<p>I\'m from Rio Grande do Sul, in southern Brazil, and I\'ve been writing professionally since 2021. I started out in <strong>Veterinary Medicine</strong>, moved into <strong>Marketing</strong> and specialized in <strong>Consumer Neuroscience</strong>.</p>',
  '<p>Soy de Rio Grande do Sul, en el sur de Brasil, y escribo profesionalmente desde 2021. Empecé en la <strong>Medicina Veterinaria</strong>, pasé al <strong>Marketing</strong> y me especialicé en <strong>Neurociencia del Consumidor</strong>.</p>'),
 ('<p>Acredito na comunicação que abre espaço para conversas relevantes e ajuda boas ideias a chegarem aonde precisam. Sou curiosa, atenta e organizada, e hoje procuro projetos onde possa unir tudo isso aos meus conhecimentos em <strong>tecnologia, IA, branding e performance</strong>.</p>',
  '<p>I believe in communication that opens room for meaningful conversations and helps good ideas get where they need to go. I\'m curious, detail-oriented and organized, and I\'m looking for projects where I can bring all of that together with what I know about <strong>technology, AI, branding and performance</strong>.</p>',
  '<p>Creo en la comunicación que abre espacio para conversaciones relevantes y ayuda a que las buenas ideas lleguen a donde tienen que llegar. Soy curiosa, atenta y organizada, y hoy busco proyectos donde pueda unir todo eso a mis conocimientos en <strong>tecnología, IA, branding y performance</strong>.</p>'),
 ('<h3 class="bio-h">Certificações</h3>', '<h3 class="bio-h">Certifications</h3>', '<h3 class="bio-h">Certificaciones</h3>'),
 ('>Governança de Inteligência Artificial ↗</a>', '>AI Governance ↗</a>', '>Gobernanza de Inteligencia Artificial ↗</a>'),
 ('>SEO e Marketing de Conteúdo ↗</a>', '>SEO and Content Marketing ↗</a>', '>SEO y Marketing de Contenidos ↗</a>'),
 ('>Empreendedorismo em Pequenas Empresas ↗</a>', '>Small Business Entrepreneurship ↗</a>', '>Emprendimiento en Pequeñas Empresas ↗</a>'),
 # contato
 ('<h2>Vamos trabalhar <em>juntos</em>?</h2>', '<h2>Shall we work <em>together</em>?</h2>', '<h2>¿Trabajamos <em>juntos</em>?</h2>'),
 ('rel="noopener">Chamar no WhatsApp</a>', 'rel="noopener">Message on WhatsApp</a>', 'rel="noopener">Escribir por WhatsApp</a>'),
 ('>Enviar e-mail</a>', '>Send an email</a>', '>Enviar e-mail</a>'),
 # galeria (interface)
 ('aria-label="Galeria de peças"', 'aria-label="Project gallery"', 'aria-label="Galería del proyecto"'),
 ('aria-label="Fechar"', 'aria-label="Close"', 'aria-label="Cerrar"'),
 ('<span class="ficha-t">Ficha técnica</span>', '<span class="ficha-t">Credits</span>', '<span class="ficha-t">Ficha técnica</span>'),
 ("+' · vídeo'", "+' · video'", "+' · video'"),
 ("+' · peça '", "+' · piece '", "+' · pieza '"),
 ('aria-label="Anterior"', 'aria-label="Previous"', 'aria-label="Anterior"'),
 ('aria-label="Próxima"', 'aria-label="Next"', 'aria-label="Siguiente"'),
]

# ---------------------------------------------------------------------------
# Galerias dos projetos: título, período, texto e ficha (texto pode ter <strong>)
# ---------------------------------------------------------------------------
P = {
 'TAG · Viva entre livros': {
  'en': dict(title='TAG · Viva entre livros', period='2026 · Sweety & Co.',
   desc='After 12 years delivering books to subscribers\' homes, TAG wanted a brand that showed everything that happens around them. In the rebrand led by Sweety & Co., I worked on the <strong>naming of the book clubs</strong>, formerly Inéditos and Curadoria and now <strong>Tag Tramas</strong> and <strong>Tag Entrelinhas</strong>. The challenge was to make <strong>each club\'s way of reading</strong> clear without putting one above the other. I also wrote the copy for the <strong>visual identity presentation</strong>, built around the concept <strong>Viva entre livros</strong> (live among books).',
   credits='Client: TAG Livros|Studio: Sweety & Co.|Project: Rebrand|My role: Club naming and copywriting|Year: 2026|Launch: November 2026'),
  'es': dict(title='TAG · Viva entre livros', period='2026 · Sweety & Co.',
   desc='Después de 12 años llevando libros a la casa de sus suscriptores, TAG quería una marca que mostrara todo lo que sucede alrededor de ellos. En el rebranding hecho por Sweety & Co., participé del <strong>naming de los clubes</strong>, que antes se llamaban Inéditos y Curadoria y hoy son <strong>Tag Tramas</strong> y <strong>Tag Entrelinhas</strong>. El desafío era dejar claro el <strong>modo de leer de cada uno</strong>, sin poner un club por encima del otro. También escribí los textos de la <strong>presentación de identidad visual</strong>, construida a partir del concepto <strong>Viva entre livros</strong> (vive entre libros).',
   credits='Cliente: TAG Livros|Estudio: Sweety & Co.|Proyecto: Rebranding|Mi participación: Naming de los clubes y redacción|Año: 2026|Lanzamiento: Noviembre de 2026')},
 'Ecossistema Itaú': {
  'en': dict(title='Itaú ecosystem', period='Since September 2022 · OLIVER Latin America',
   desc='I\'ve been writing for Itaú since 2022 at OLIVER\'s in-house agency, and today I work on both consumer and business accounts. On the B2C side, I worked on the <strong>Itaú Personnalité rebrand</strong>, the bank\'s high-income segment, which got new offers, a new tone of voice and a new visual identity, and I created pieces for Uniclass, Retail, Itaú Shop, Insurance, Foreign Exchange and Investments. On the B2B side, I write for <strong>Itaú Empresas, Itaú Emps, Rede and Itaú BBA</strong>. The work covers the <strong>app, emails, CRM journeys and performance ads</strong>, as well as the website, campaigns and regulatory communication.',
   credits='Client: Itaú Unibanco|Agency: OLIVER Latin America|B2C: Personnalité, Uniclass, Retail, Itaú Shop, Insurance, Foreign Exchange and Investments|B2B: Itaú Empresas, Itaú Emps, Rede and Itaú BBA|My role: Copy for app, emails, CRM, performance, website and campaigns|Period: Since September 2022'),
  'es': dict(title='Ecosistema Itaú', period='Desde septiembre de 2022 · OLIVER Latin America',
   desc='Escribo para Itaú desde 2022, en la agencia in-house de OLIVER, y hoy atiendo tanto a personas como a empresas. En B2C, participé del <strong>rebranding de Itaú Personnalité</strong>, el segmento de alta renta del banco, que estrenó nuevas ofertas, tono de voz e identidad visual, y creé piezas para Uniclass, Retail, Itaú Shop, Seguros, Cambio e Inversiones. En B2B, escribo para <strong>Itaú Empresas, Itaú Emps, Rede e Itaú BBA</strong>. El trabajo incluye <strong>app, e-mails, flujos de CRM y piezas de performance</strong>, además de sitio, campañas y comunicación regulatoria.',
   credits='Cliente: Itaú Unibanco|Agencia: OLIVER Latin America|B2C: Personnalité, Uniclass, Retail, Itaú Shop, Seguros, Cambio e Inversiones|B2B: Itaú Empresas, Itaú Emps, Rede e Itaú BBA|Mi participación: Redacción para app, e-mails, CRM, performance, sitio y campañas|Período: Desde septiembre de 2022')},
 'Teddy Glow': {
  'en': dict(title='Teddy Glow', period='2026 · Sweety & Co.',
   desc='Teddy Fresh is a streetwear brand known for its playful, expressive style, and Teddy Glow is its cosmetics line. The challenge was to carry that personality into a market where texture, feel and finish matter as much as attitude. Sweety created an identity with vibrant colors, geometric shapes and packaging that becomes a collectible, with sculptural caps and teddy bear charms. I joined the project writing the <strong>launch copy in English and Portuguese</strong> and working on the brand\'s <strong>verbal identity refinements</strong>.',
   credits='Client: Teddy Fresh (United States)|Studio: Sweety & Co.|Project: Branding, visual identity and packaging|My role: Launch copy in EN and PT and verbal identity refinements|Recognition: LAD Awards 2026 (bronze, packaging) and The Dieline Awards 2026'),
  'es': dict(title='Teddy Glow', period='2026 · Sweety & Co.',
   desc='Teddy Fresh es una marca de streetwear conocida por su estilo divertido y expresivo, y Teddy Glow es su línea de cosméticos. El desafío era llevar esa personalidad a un mercado donde la textura, el tacto y el acabado importan tanto como la actitud. Sweety creó una identidad con colores vibrantes, formas geométricas y empaques que se vuelven objetos de colección, con tapas escultóricas y dijes de osito. Participé del proyecto escribiendo los <strong>textos de difusión en inglés y portugués</strong> y en los <strong>ajustes de identidad verbal</strong> de la marca.',
   credits='Cliente: Teddy Fresh (Estados Unidos)|Estudio: Sweety & Co.|Proyecto: Branding, identidad visual y empaque|Mi participación: Textos de difusión en EN y PT y ajustes de identidad verbal|Reconocimiento: LAD Awards 2026 (bronce en empaque) y The Dieline Awards 2026')},
 'Zoza': {
  'en': dict(title='Zoza', period='2026 · Sweety & Co.',
   desc='Zoza is a fruit soda made with natural ingredients and no added sugar, designed for people who love soda and want a lighter everyday option. The name comes from <strong>"gasosa"</strong>, an old, affectionate Brazilian word for soda, bringing together the nostalgia of classic brands with a light, modern sound. I worked on the <strong>branding refinements</strong> and wrote the project\'s <strong>launch copy</strong>.',
   credits='Client: Zoza (Brazil)|Studio: Sweety & Co.|Project: Naming, branding, visual identity and packaging|My role: Launch copy and branding refinements|Recognition: BDA 2026 (bronze, naming) and LAD Awards 2026 (bronze, packaging)'),
  'es': dict(title='Zoza', period='2026 · Sweety & Co.',
   desc='Zoza es un refresco de fruta hecho con ingredientes naturales y sin azúcar añadido, pensado para quien disfruta del refresco y busca una opción más ligera para el día a día. El nombre viene de <strong>"gasosa"</strong>, una forma antigua y cariñosa de llamar al refresco en Brasil, y une la nostalgia de las marcas tradicionales con un sonido ligero y actual. Participé de los <strong>ajustes de branding</strong> y escribí los <strong>textos de difusión</strong> del proyecto.',
   credits='Cliente: Zoza (Brasil)|Estudio: Sweety & Co.|Proyecto: Naming, branding, identidad visual y empaque|Mi participación: Textos de difusión y ajustes de branding|Reconocimiento: BDA 2026 (bronce en naming) y LAD Awards 2026 (bronce en empaque)')},
 'Salted': {
  'en': dict(title='Salted', period='2026 · Sweety & Co.',
   desc='Salted is a German skincare brand with marine-based formulas. As the line grew, the packaging needed more clarity and consistency, so Sweety reorganized the system around the ocean, with a clearer information hierarchy and a palette inspired by coral reefs. I worked on the <strong>verbal identity refinements</strong> and wrote the project\'s <strong>launch copy</strong>.',
   credits='Client: Salted (Germany)|Studio: Sweety & Co.|Project: Branding, visual identity and packaging|My role: Launch copy and verbal identity refinements|Recognition: LAD Awards 2026 (bronze, packaging)'),
  'es': dict(title='Salted', period='2026 · Sweety & Co.',
   desc='Salted es una marca alemana de skincare con fórmulas de origen marino. Con la línea creciendo, los empaques necesitaban más claridad y coherencia, y Sweety reorganizó el sistema a partir del océano, con una jerarquía de información más clara y una paleta inspirada en los arrecifes de coral. Participé de los <strong>ajustes de identidad verbal</strong> y escribí los <strong>textos de difusión</strong> del proyecto.',
   credits='Cliente: Salted (Alemania)|Estudio: Sweety & Co.|Proyecto: Branding, identidad visual y empaque|Mi participación: Textos de difusión y ajustes de identidad verbal|Reconocimiento: LAD Awards 2026 (bronce en empaque)')},
 'Campanhas institucionais e KVs': {
  'en': dict(title='Corporate campaigns and KVs', period='January to March 2026 · Cadastra',
   desc='Key visual concepts and corporate campaigns for Cadastra itself. The project is about to launch, and the pieces will be added here once they go live.',
   credits='Client: Cadastra|Deliverables: Key visual concepts and corporate campaigns|My role: Concept and copywriting|Period: January to March 2026|Status: About to launch'),
  'es': dict(title='Campañas institucionales y KVs', period='Enero a marzo de 2026 · Cadastra',
   desc='Creación de conceptos para KVs y campañas institucionales de la propia Cadastra. El proyecto está en fase de lanzamiento, y las piezas entran aquí apenas salgan al aire.',
   credits='Cliente: Cadastra|Entregas: Conceptos para KVs y campañas institucionales|Mi participación: Concepto y redacción|Período: Enero a marzo de 2026|Estado: En fase de lanzamiento')},
 'Wyden e Estácio': {
  'en': dict(title='Wyden and Estácio', period='January to March 2026 · Cadastra',
   desc='Digital media copy for major education brands Estácio and Wyden, including performance banners for undergraduate, online graduate and international programs, plus pieces for activations on Big Brother Brasil 2026.',
   credits='Clients: Wyden and Estácio|Agency: Cadastra|Deliverables: Performance banners and pieces for BBB 2026 activations|My role: Copywriting|Period: January to March 2026'),
  'es': dict(title='Wyden y Estácio', period='Enero a marzo de 2026 · Cadastra',
   desc='Redacción para medios digitales de grandes marcas del sector educativo, como Estácio y Wyden, con banners de performance para grado, posgrado a distancia y programas internacionales, además de piezas para activaciones en el BBB 2026.',
   credits='Clientes: Wyden y Estácio|Agencia: Cadastra|Entregas: Banners de performance y piezas para activaciones en el BBB 2026|Mi participación: Redacción|Período: Enero a marzo de 2026')},
 'Oracle Red Bull Racing': {
  'en': dict(title='Oracle Red Bull Racing', period='2025 to 2026 · WPP Production',
   desc='Social media content creation and review supporting the extension of the partnership between Oracle and Red Bull Racing, with posts in Portuguese and Spanish and cultural adaptation between the two languages.',
   credits='Client: Oracle|Agency: WPP Production|Deliverables: Social media posts in Portuguese and Spanish|My role: Creation, review and adaptation between languages|Period: 2025 to 2026'),
  'es': dict(title='Oracle Red Bull Racing', period='2025 a 2026 · WPP Production',
   desc='Creación y revisión de contenido para redes sociales en apoyo a la extensión de la alianza entre Oracle y Red Bull Racing, con posts en portugués y español y adaptación cultural entre los dos idiomas.',
   credits='Cliente: Oracle|Agencia: WPP Production|Entregas: Posts para redes sociales en portugués y español|Mi participación: Creación, revisión y adaptación entre idiomas|Período: 2025 a 2026')},
 'Zurich Seguros': {
  'en': dict(title='Zurich Insurance', period='2025 to 2026 · WPP Production',
   desc='Creation and review of social media pieces for Zurich, including posts, stories, carousels and video scripts, such as the Consumer Month campaign for Zurich mobile phone insurance. I also helped develop the brand\'s editorial calendar.',
   credits='Client: Zurich Seguros|Agency: WPP Production|Deliverables: Posts, stories, carousels, video scripts and editorial calendar|My role: Creation and review|Period: 2025 to 2026'),
  'es': dict(title='Zurich Seguros', period='2025 a 2026 · WPP Production',
   desc='Creación y revisión de piezas para las redes sociales de Zurich, con posts, stories, carruseles y guiones de video, como la campaña del Mes del Consumidor del seguro Zurich Celular. También apoyé el desarrollo del calendario editorial de la marca.',
   credits='Cliente: Zurich Seguros|Agencia: WPP Production|Entregas: Posts, stories, carruseles, guiones de video y calendario editorial|Mi participación: Creación y revisión|Período: 2025 a 2026')},
 'SECOM SP · São Paulo Pra Toda Obra': {
  'en': dict(title='SECOM SP · São Paulo Pra Toda Obra', period='July 2025 · WPP Production',
   desc='Proofreading and standardizing copy for the São Paulo Pra Toda Obra project, a São Paulo State Government campaign, with pieces produced by Hogarth. Copy adjustments across different formats, with real-time changes and a high volume of deliverables.',
   credits='Client: SECOM SP|Agency: WPP Production, with Hogarth|Project: São Paulo Pra Toda Obra|My role: Proofreading and copy standardization|Period: July 2025'),
  'es': dict(title='SECOM SP · São Paulo Pra Toda Obra', period='Julio de 2025 · WPP Production',
   desc='Revisión y estandarización de textos para el proyecto São Paulo Pra Toda Obra, del Gobierno del Estado de São Paulo, con piezas entregadas por Hogarth. Ajustes de texto en distintos formatos, con cambios en tiempo real y un alto volumen de entregas.',
   credits='Cliente: SECOM SP|Agencia: WPP Production, con Hogarth|Proyecto: São Paulo Pra Toda Obra|Mi participación: Revisión y estandarización de textos|Período: Julio de 2025')},
 'O Voo das Andorinhas': {
  'en': dict(title='O Voo das Andorinhas', period='August 2024 · OLIVER Latin America',
   desc='The O Voo das Andorinhas (The Flight of the Swallows) exhibition was created to celebrate the 250th anniversary of Campinas at the Investment Center Campinas, as an exclusive experience for Itaú Personnalité clients. I created the name and wrote the invitations, emails and texts that accompanied the works of artist Lucas Paulucci, keeping the experience consistent from start to finish.',
   credits='Client: Itaú Personnalité|Agency: OLIVER Latin America|Artist: Lucas Paulucci|Venue: Investment Center Campinas|My role: Naming, invitations, emails and artwork texts|Date: August 2024'),
  'es': dict(title='O Voo das Andorinhas', period='Agosto de 2024 · OLIVER Latin America',
   desc='La exposición O Voo das Andorinhas (El vuelo de las golondrinas) se creó para celebrar los 250 años de Campinas en el Investment Center Campinas, en una acción exclusiva para clientes de Itaú Personnalité. Me encargué del nombre y de escribir las invitaciones, los e-mails y los textos que acompañaron las obras del artista Lucas Paulucci, para que la experiencia fuera coherente de principio a fin.',
   credits='Cliente: Itaú Personnalité|Agencia: OLIVER Latin America|Artista: Lucas Paulucci|Lugar: Investment Center Campinas|Mi participación: Naming, invitaciones, e-mails y textos de las obras|Fecha: Agosto de 2024')},
 "L'Occitane au Brésil": {
  'en': dict(title="L'Occitane au Brésil", period='September to October 2024',
   desc="An update to L'Occitane au Brésil's reseller landing page. The main challenge was balancing the brand's light, relaxed tone with a persuasive approach that showed the earning and growth potential within the network. The copy was written to spark desire and highlight a product line inspired by Brazilian nature, resulting in a more engaging and strategic page.",
   credits="Client: L'Occitane au Brésil|Deliverable: Reseller landing page|My role: Verbal identity and copywriting|Period: September to October 2024"),
  'es': dict(title="L'Occitane au Brésil", period='Septiembre a octubre de 2024',
   desc="Actualización de la landing page de revendedoras de L'Occitane au Brésil. El principal desafío fue equilibrar el tono ligero y relajado de la marca con un enfoque persuasivo que mostrara el potencial de ganancias y crecimiento dentro de la red. Los textos buscaron despertar deseo y valorizar un portafolio inspirado en la naturaleza brasileña, con una página más atractiva y estratégica como resultado.",
   credits="Cliente: L'Occitane au Brésil|Entrega: Landing page de revendedoras|Mi participación: Identidad verbal y redacción|Período: Septiembre a octubre de 2024")},
 'Claims para e-commerce': {
  'en': dict(title='E-commerce claims', period='May to July 2023 · Outpromo',
   desc='A project for Gillette Venus, Old Spice, Heinz and Hemmer. Based on each brand\'s goals, we created persuasive claims used across e-commerce materials such as eStores, galleries, product pages and line banners, keeping visual identity and tone of voice consistent on every platform.',
   credits='Brands: Gillette Venus, Old Spice, Heinz and Hemmer|Agency: Outpromo|Deliverables: Claims for eStores, galleries, product pages and line banners|My role: Copywriting|Period: May to July 2023'),
  'es': dict(title='Claims para e-commerce', period='Mayo a julio de 2023 · Outpromo',
   desc='Participación en un proyecto para Gillette Venus, Old Spice, Heinz y Hemmer. A partir de los objetivos de cada marca, creamos claims persuasivos usados en distintos materiales de e-commerce, como eStores, galerías, páginas de producto y banners de línea, manteniendo la identidad visual y el tono de voz en todas las plataformas.',
   credits='Marcas: Gillette Venus, Old Spice, Heinz y Hemmer|Agencia: Outpromo|Entregas: Claims para eStores, galerías, páginas de producto y banners de línea|Mi participación: Redacción|Período: Mayo a julio de 2023')},
 'STB · Páginas de destinos': {
  'en': dict(title='STB · Destination pages', period='December 2022 to March 2023 · Student Travel Bureau',
   desc='Writing and reviewing content for 45 study abroad destination pages, joining alignment meetings and doing extensive research in different languages.',
   credits='Client: Student Travel Bureau|Deliverables: 45 study abroad destination pages|My role: Writing, review and research in different languages|Period: December 2022 to March 2023'),
  'es': dict(title='STB · Páginas de destinos', period='Diciembre de 2022 a marzo de 2023 · Student Travel Bureau',
   desc='Creación y revisión de contenido para 45 páginas de destinos de intercambio, con participación en reuniones de alineamiento e investigación extensa en distintos idiomas.',
   credits='Cliente: Student Travel Bureau|Entregas: 45 páginas de destinos de intercambio|Mi participación: Creación, revisión e investigación en distintos idiomas|Período: Diciembre de 2022 a marzo de 2023')},
}

COVER_RE = re.compile(r'<div class="cover"(?:[^>"]|"[^"]*")*>')

def attr(v):
    return html.escape(v, quote=True)

def build(lang, idx):
    pages = dict(PAGES)
    used = set()
    for row in sorted(T, key=lambda r: -len(r[0])):
        for k in pages:
            if row[0] in pages[k]:
                pages[k] = pages[k].replace(row[0], row[idx]); used.add(row[0])
    missing = [r[0][:70] for r in T if r[0] not in used]
    s = pages['index']
    out, last = [], 0
    found = set()
    for m in COVER_RE.finditer(s):
        tag = m.group(0)
        t = re.search(r'data-title="([^"]*)"', tag)
        if t:
            key = html.unescape(t.group(1))
            if key in P:
                found.add(key)
                d = P[key][lang]
                for a in ('title', 'period', 'desc', 'credits'):
                    name = 'data-' + a
                    if f' {name}="' in tag:
                        tag = re.sub(r' ' + name + r'="[^"]*"', lambda _: f' {name}="{attr(d[a])}"', tag)
        out.append(s[last:m.start()]); out.append(tag); last = m.end()
    out.append(s[last:])
    pages['index'] = ''.join(out)
    missing += [f'galeria sem tradução: {k}' for k in P if k not in found]
    if missing:
        sys.exit(f'[{lang}] textos não encontrados:\n  ' + '\n  '.join(missing))
    for k, s in pages.items():
        s = s.replace('class="on" hreflang="pt-BR"', 'hreflang="pt-BR"')
        s = s.replace(f'.html" hreflang="{lang}">', f'.html" class="on" hreflang="{lang}">')
        s = s.replace('href="sobre.html"', f'href="sobre-{lang}.html"').replace('href="index.html#', f'href="{lang}.html#').replace('<a class="logo" href="index.html"', f'<a class="logo" href="{lang}.html"')
        # o seletor de idioma volta a apontar pras versões certas
        s = s.replace(f'<a href="sobre-{lang}.html" hreflang="pt-BR">', '<a href="sobre.html" hreflang="pt-BR">')
        name = f'{lang}.html' if k == 'index' else f'sobre-{lang}.html'
        (ROOT / name).write_text(s, encoding='utf-8')
        print(name, 'gerado')

build('en', 1)
build('es', 2)
