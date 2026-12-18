# Gera en.html e es.html a partir do index.html (português).
# Uso: python3 tools/i18n.py
# Cada texto em português precisa existir no index.html; se não existir, o script para e avisa.
import html, re, sys, pathlib

ROOT = pathlib.Path(__file__).resolve().parent.parent
SRC = (ROOT / 'index.html').read_text(encoding='utf-8')

# ---------------------------------------------------------------------------
# Textos soltos da página: (português, inglês, espanhol), no HTML como está no arquivo
# ---------------------------------------------------------------------------
T = [
 ('<html lang="pt-BR">', '<html lang="en">', '<html lang="es">'),
 ('<title>Gabriela Cunha | Redatora e Brand Strategist</title>', '<title>Gabriela Cunha | Copywriter and Brand Strategist</title>', '<title>Gabriela Cunha | Redactora y Brand Strategist</title>'),
 ('content="Gabriela Cunha, redatora e brand strategist desde 2021. Branding, performance e conteúdo pra marcas como Itaú, Heinz, Zurich, Oracle e L\'Occitane."',
  'content="Gabriela Cunha, copywriter and brand strategist since 2021. Branding, performance and content for brands like Itaú, Heinz, Zurich, Oracle and L\'Occitane."',
  'content="Gabriela Cunha, redactora y brand strategist desde 2021. Branding, performance y contenido para marcas como Itaú, Heinz, Zurich, Oracle y L\'Occitane."'),
 ('aria-label="Abrir menu"', 'aria-label="Open menu"', 'aria-label="Abrir menú"'),
 ('href="#projetos">Projetos</a>', 'href="#projetos">Projects</a>', 'href="#projetos">Proyectos</a>'),
 ('href="#experiencia">Experiência</a>', 'href="#experiencia">Experience</a>', 'href="#experiencia">Experiencia</a>'),
 ('href="#escrita">Escrita</a>', 'href="#escrita">Writing</a>', 'href="#escrita">Escritura</a>'),
 ('href="#sobre">Sobre</a>', 'href="#sobre">About</a>', 'href="#sobre">Sobre mí</a>'),
 ('href="#contato">Contato</a>', 'href="#contato">Contact</a>', 'href="#contato">Contacto</a>'),
 ('?text=Ol%C3%A1%21+Encontrei+seu+portf%C3%B3lio+e+gostaria+de+conversar.', '?text=Hi%21+I+found+your+portfolio+and+would+like+to+talk.', '?text=%C2%A1Hola%21+Vi+tu+portafolio+y+me+gustar%C3%ADa+conversar.'),
 ('rel="noopener">Vamos conversar</a>', 'rel="noopener">Let\'s talk</a>', 'rel="noopener">Conversemos</a>'),
 ('<div class="ola">Olá!</div>', '<div class="ola">Hi!</div>', '<div class="ola">¡Hola!</div>'),
 ('<h1>Me chamo <span class="hl">Gabriela Cunha</span>.</h1>', '<h1>I\'m <span class="hl">Gabriela Cunha</span>.</h1>', '<h1>Me llamo <span class="hl">Gabriela Cunha</span>.</h1>'),
 ('<p>Redatora desde 2021, formada em <strong>Marketing</strong>, especialista em <strong>Neurociência do Consumidor</strong> e <strong>Médica Veterinária</strong>.</p>',
  '<p>Copywriter since 2021, with a degree in <strong>Marketing</strong>, a specialization in <strong>Consumer Neuroscience</strong> and a background in <strong>Veterinary Medicine</strong>.</p>',
  '<p>Redactora desde 2021, graduada en <strong>Marketing</strong>, especialista en <strong>Neurociencia del Consumidor</strong> y <strong>Médica Veterinaria</strong>.</p>'),
 ('href="#projetos">Ver projetos</a>', 'href="#projetos">See projects</a>', 'href="#projetos">Ver proyectos</a>'),
 ('href="#contato">Entrar em contato</a>', 'href="#contato">Get in touch</a>', 'href="#contato">Contactarme</a>'),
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
 ('class="more open-case">Ver projeto →</button>', 'class="more open-case">View project →</button>', 'class="more open-case">Ver proyecto →</button>'),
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
 # experiência
 ('<span class="label">Trajetória</span>', '<span class="label">Career</span>', '<span class="label">Trayectoria</span>'),
 ('<h2>Onde já trabalhei</h2>', '<h2>Where I\'ve worked</h2>', '<h2>Dónde he trabajado</h2>'),
 ('<span class="job-when">set. 2026 – hoje</span>', '<span class="job-when">Sep 2026 – present</span>', '<span class="job-when">sep. 2026 – hoy</span>'),
 ('<p>Documentação técnica em inglês para BSV Blockchain e Rillet, com docs-as-code no GitHub e Mintlify.</p>',
  '<p>Developer documentation in English for BSV Blockchain and Rillet, using docs-as-code with GitHub and Mintlify.</p>',
  '<p>Documentación técnica en inglés para BSV Blockchain y Rillet, con docs-as-code en GitHub y Mintlify.</p>'),
 ('<span class="job-when">set. 2022 – hoje</span>', '<span class="job-when">Sep 2022 – present</span>', '<span class="job-when">sep. 2022 – hoy</span>'),
 ('<span class="job-role">Redatora Pleno</span>', '<span class="job-role">Mid-level Copywriter</span>', '<span class="job-role">Redactora semisenior</span>'),
 ('<p>iHouse do Itaú, com passagens por Personnalité, Uniclass, Varejo, Itaú Empresas, Rede e Itaú BBA. Comecei como Redatora Júnior.</p>',
  '<p>Itaú\'s in-house agency, working across Personnalité, Uniclass, Retail, Itaú Empresas, Rede and Itaú BBA. I started as a Junior Copywriter.</p>',
  '<p>Agencia in-house de Itaú, en Personnalité, Uniclass, Retail, Itaú Empresas, Rede e Itaú BBA. Empecé como Redactora junior.</p>'),
 ('<span class="job-when">ago. 2026 – out. 2026</span>', '<span class="job-when">Aug 2026 – Oct 2026</span>', '<span class="job-when">ago. 2026 – oct. 2026</span>'),
 ('<span class="job-role">Redatora freelancer</span>', '<span class="job-role">Freelance Copywriter</span>', '<span class="job-role">Redactora freelance</span>'),
 ('<p>Campanhas de varejo do Fort Atacadista, de KVs a mídia paga, roteiros e OOH.</p>',
  '<p>Retail campaigns for Fort Atacadista, from key visuals to paid media, scripts and OOH.</p>',
  '<p>Campañas de retail para Fort Atacadista, desde KVs hasta medios pagos, guiones y OOH.</p>'),
 ('<span class="job-when">mar. 2026 – ago. 2026</span>', '<span class="job-when">Mar 2026 – Aug 2026</span>', '<span class="job-when">mar. 2026 – ago. 2026</span>'),
 ('<span class="job-role">Copywriter e Brand Strategist</span>', '<span class="job-role">Copywriter and Brand Strategist</span>', '<span class="job-role">Redactora y Brand Strategist</span>'),
 ('<p>Naming, identidade verbal e textos de divulgação para projetos de branding.</p>',
  '<p>Naming, verbal identity and launch copy for branding projects.</p>',
  '<p>Naming, identidad verbal y textos de difusión para proyectos de branding.</p>'),
 ('<span class="job-when">jan. 2026 – mar. 2026</span>', '<span class="job-when">Jan 2026 – Mar 2026</span>', '<span class="job-when">ene. 2026 – mar. 2026</span>'),
 ('<p>Estácio, Wyden e campanhas institucionais da própria agência.</p>', '<p>Estácio, Wyden and the agency\'s own corporate campaigns.</p>', '<p>Estácio, Wyden y campañas institucionales de la propia agencia.</p>'),
 ('<span class="job-when">jun. 2025 – ago. 2026</span>', '<span class="job-when">Jun 2025 – Aug 2026</span>', '<span class="job-when">jun. 2025 – ago. 2026</span>'),
 ('<span class="job-role">Redatora Pleno freelancer</span>', '<span class="job-role">Freelance Mid-level Copywriter</span>', '<span class="job-role">Redactora semisenior freelance</span>'),
 ('<p>Zurich, Oracle Red Bull Racing, SECOM SP e tradução de roteiros da Mattel.</p>', '<p>Zurich, Oracle Red Bull Racing, SECOM SP and script translation for Mattel.</p>', '<p>Zurich, Oracle Red Bull Racing, SECOM SP y traducción de guiones para Mattel.</p>'),
 ('<span class="job-when">abr. 2022 – set. 2022</span>', '<span class="job-when">Apr 2022 – Sep 2022</span>', '<span class="job-when">abr. 2022 – sep. 2022</span>'),
 ('<span class="job-role">Redatora Júnior</span>', '<span class="job-role">Junior Copywriter</span>', '<span class="job-role">Redactora junior</span>'),
 ('<p>Blog, SEO, e-mails, eBooks e landing pages. A agência se chamava Fluxo na época.</p>', '<p>Blog posts, SEO, emails, eBooks and landing pages. The agency was called Fluxo at the time.</p>', '<p>Blog, SEO, e-mails, eBooks y landing pages. En ese momento la agencia se llamaba Fluxo.</p>'),
 ('<h3>Projetos freelance</h3>', '<h3>Freelance projects</h3>', '<h3>Proyectos freelance</h3>'),
 ('<span class="job-role">Redatora</span>', '<span class="job-role">Copywriter</span>', '<span class="job-role">Redactora</span>'),
 ('<p>L&#39;Occitane au Brésil, Outpromo, Student Travel Bureau, VBPO e outras marcas.</p>', '<p>L&#39;Occitane au Brésil, Outpromo, Student Travel Bureau, VBPO and other brands.</p>', '<p>L&#39;Occitane au Brésil, Outpromo, Student Travel Bureau, VBPO y otras marcas.</p>'),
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
 ('<span class="label">Bastidores</span>', '<span class="label">Behind the scenes</span>', '<span class="label">Detrás de escena</span>'),
 ('<h2>Sobre mim</h2>', '<h2>About me</h2>', '<h2>Sobre mí</h2>'),
 ('<p>Sou do Rio Grande do Sul e escrevo profissionalmente desde 2021. Comecei na <strong>Medicina Veterinária</strong>, migrei pro <strong>Marketing</strong> e me especializei em <strong>Neurociência do Consumidor</strong>.</p>',
  '<p>I\'m from Rio Grande do Sul, in southern Brazil, and I\'ve been writing professionally since 2021. I started out in <strong>Veterinary Medicine</strong>, moved into <strong>Marketing</strong> and specialized in <strong>Consumer Neuroscience</strong>.</p>',
  '<p>Soy de Rio Grande do Sul, en el sur de Brasil, y escribo profesionalmente desde 2021. Empecé en la <strong>Medicina Veterinaria</strong>, pasé al <strong>Marketing</strong> y me especialicé en <strong>Neurociencia del Consumidor</strong>.</p>'),
 ('<p>Acredito na comunicação que abre espaço para conversas relevantes e ajuda boas ideias a chegarem aonde precisam. Sou curiosa, atenta e organizada, e hoje procuro projetos onde possa unir tudo isso aos meus conhecimentos em <strong>tecnologia, IA, branding e performance</strong>.</p>',
  '<p>I believe in communication that opens room for meaningful conversations and helps good ideas get where they need to go. I\'m curious, detail-oriented and organized, and I\'m looking for projects where I can bring all of that together with what I know about <strong>technology, AI, branding and performance</strong>.</p>',
  '<p>Creo en la comunicación que abre espacio para conversaciones relevantes y ayuda a que las buenas ideas lleguen a donde tienen que llegar. Soy curiosa, atenta y organizada, y hoy busco proyectos donde pueda unir todo eso a mis conocimientos en <strong>tecnología, IA, branding y performance</strong>.</p>'),
 ('🐶 Mãe do Mike', '🐶 Mike\'s mom', '🐶 Mamá de Mike'),
 ('🐱 Mãe da Jinx, do Will e do Boris', '🐱 Mom to Jinx, Will and Boris', '🐱 Mamá de Jinx, Will y Boris'),
 ('🏃‍♀️ Corredora de provas de rua', '🏃‍♀️ Road race runner', '🏃‍♀️ Corredora de carreras de calle'),
 ('🥾 Trilheira nas horas vagas', '🥾 Weekend hiker', '🥾 Senderista en mis ratos libres'),
 ('📚 Sempre com um livro (ou o Kindle) por perto', '📚 Always with a book (or my Kindle) nearby', '📚 Siempre con un libro (o el Kindle) cerca'),
 ('✈️ Viajante em construção', '✈️ Traveler in the making', '✈️ Viajera en construcción'),
 ('<h3>Formação</h3>', '<h3>Education</h3>', '<h3>Formación</h3>'),
 ('<strong>Bacharelado em Marketing</strong>', '<strong>Bachelor\'s in Marketing</strong>', '<strong>Licenciatura en Marketing</strong>'),
 ('<strong>Neurociência do Consumidor</strong><small>Unyleya · Especialização</small>', '<strong>Consumer Neuroscience</strong><small>Unyleya · Graduate specialization</small>', '<strong>Neurociencia del Consumidor</strong><small>Unyleya · Especialización</small>'),
 ('<strong>Bacharelado em Medicina Veterinária</strong>', '<strong>Doctor of Veterinary Medicine</strong>', '<strong>Medicina Veterinaria</strong>'),
 ('>Certificações</h3>', '>Certifications</h3>', '>Certificaciones</h3>'),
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
    s = SRC
    missing = []
    for row in sorted(T, key=lambda r: -len(r[0])):
        pt, tr = row[0], row[idx]
        if pt not in s:
            missing.append(pt[:70])
            continue
        s = s.replace(pt, tr)
    # galerias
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
    s = ''.join(out)
    missing += [f'galeria sem tradução: {k}' for k in P if k not in found]
    # seletor de idioma
    s = s.replace('<a href="index.html" class="on" hreflang="pt-BR">PT</a>', '<a href="index.html" hreflang="pt-BR">PT</a>')
    s = s.replace(f'<a href="{lang}.html" hreflang="{lang}">', f'<a href="{lang}.html" class="on" hreflang="{lang}">')
    if missing:
        sys.exit(f'[{lang}] textos não encontrados no index.html:\n  ' + '\n  '.join(missing))
    (ROOT / f'{lang}.html').write_text(s, encoding='utf-8')
    print(f'{lang}.html gerado')

build('en', 1)
build('es', 2)
