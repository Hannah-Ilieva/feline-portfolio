// ─────────────────────────────────────────────────────────────────────────────
//  Feline portfolio content: the ONE place to edit your details.
//  Both the 2D page (lite.html) and the 3D bakery panels read from this file.
//  Delete any entry you don't need; add more by copying an existing { … } block.
//  Links: leave as '' to hide that button.
// ─────────────────────────────────────────────────────────────────────────────

export const profile = {
  name: 'Yohannah Ilieva',
  location: 'Montreal, Quebec',
  // Short line shown on the 3D intro screen.
  tagline: 'Mathematical & Computational Finance · Concordia University',
  // Each string is one paragraph. The LAST paragraph is shown in bold.
  bio: [
    'I study Mathematical and Computational Finance at Concordia University (GPA 4.15/4.30) and build quantitative tools in Python and C++, from mortality models to market-neutral portfolios.',
    'Incoming actuarial intern at Intact (Pricing, Winter 2027) and Optimum Financial Group (Corporate, Summer 2027).',
  ],
  email: 'yohannahilieva@gmail.com',
  github: 'https://github.com/Hannah-Ilieva',
  linkedin: 'https://www.linkedin.com/in/yohannahilieva',
  cv: './cv.pdf',
  photo: '',          // optional photo of you, e.g. './me.jpg' (square works best). Empty = show the bakery.
  credit: false,      // footer line crediting Nicholas's koi portfolio for the layout. Set true to show.
};
// How the site appears in Google, Bing, LinkedIn, iMessage, Slack…
// After editing anything in this file, run  node tools/build-site.mjs  so the
// search-engine copy of the pages (and their link previews) stays in sync.
export const site = {
  // The public address, ending in /. Change this one line if you move to a custom domain.
  url: 'https://hannah-ilieva.github.io/feline-portfolio/',
  // Other names people might search for you by (used only in structured data).
  alternateNames: ['Hannah Ilieva'],
  // Browser tab + search result headline for the 3D home page (aim for ≤ 60 characters).
  title: 'Yohannah Ilieva · Quant & Actuarial Finance Portfolio',
  // Search result snippet (aim for ≤ 160 characters).
  description: 'Yohannah Ilieva: Mathematical & Computational Finance student at Concordia in Montreal. Quant and actuarial projects in Python and C++.',
  // Same, for the 2D page.
  liteTitle: 'Yohannah Ilieva · Experience, Projects & Résumé',
  liteDescription: 'Résumé of Yohannah Ilieva, Concordia Mathematical & Computational Finance student: actuarial internships, quant projects, competitions and skills.',
  // Link-preview images and their description for screen readers.
  // Both are drawn by  node tools/build-images.mjs  from your name, tagline and the bakery art.
  image: 'og-card.jpg',          // 1200×630: LinkedIn, X, Facebook, Slack, Discord, iMessage
  imageSquare: 'og-square.jpg',  // 800×800: offered second, for apps that show a square thumbnail
  imageAlt: 'Yohannah Ilieva, Mathematical & Computational Finance, Concordia University: portfolio card with the Feline lavender cat bakery.',
  // Paste the codes from Google Search Console / Bing Webmaster Tools ("HTML tag" method).
  googleVerification: '',
  bingVerification: '',
};

// Any entry can also take  logo: './logos/name.png'  (falls back to the purple monogram).
// Tech names in tags/skills get an icon automatically when known (see TECH in viewer/render.js).

export const education = [
  {
    title: 'Concordia University',
    subtitle: 'Bachelor of Mathematical and Computational Finance · GPA 4.15/4.30',
    dates: 'Aug 2025 – Present',
    place: 'Montreal, Quebec',
    logo: './logos/concordia.png',
    bullets: [],
  },
  {
    title: 'Vanier College',
    subtitle: 'Pure and Applied Science DEC · R Score 34.5',
    dates: 'Aug 2023 – Jun 2025',
    place: 'Montreal, Quebec',
    logo: './logos/vanier.png',
    bullets: [],
  },
];

// Shown as its own section, right after Education.
export const credentials = [
  { title: 'SOA Exam P (Probability)', subtitle: 'Society of Actuaries', dates: 'Passed · Sep 2026', logo: './logos/soa.png', bullets: [] },
  { title: 'SOA Exam FM (Financial Mathematics)', subtitle: 'Society of Actuaries', dates: 'Planned · Feb 2027', logo: './logos/soa.png', bullets: [] },
  { title: 'Options 101', subtitle: 'Akuna Capital', dates: 'Certification', logo: './logos/akuna.png', bullets: [] },
  { title: 'Actuarial Simulation', subtitle: 'AIG · Forage', dates: 'Certification', logo: './logos/aig.png', bullets: [] },
];

export const experience = [
  {
    title: 'Actuarial Intern, Corporate Team (Incoming)',
    subtitle: 'Optimum Financial Group',
    dates: 'May 2027 – Sep 2027',
    place: 'Montreal, Quebec',
    logo: './logos/optimum.svg',
    bullets: ['Support reserve calculations, insurance experience analysis, risk management, and predictive modelling.'],
  },
  {
    title: 'Actuarial Intern, Pricing Team (Incoming)',
    subtitle: 'Intact',
    dates: 'Jan 2027 – Apr 2027',
    place: 'Montreal, Quebec',
    logo: './logos/intact.png',
    bullets: ['Analyze portfolio profitability and claim frequency and severity trends to support pricing model improvements.'],
  },
  {
    title: 'Corporate Lending and Risk Management Intern',
    subtitle: 'BNP Paribas',
    dates: 'Mar 2026 – Dec 2026',
    place: 'Montreal, Quebec',
    logo: './logos/bnp-paribas.jpg',
    bullets: [
      'Developed Python automation workflows utilizing local LLMs to streamline document processing, cutting manual data extraction time by 40% across 100+ monthly financial files.',
      'Reviewed and validated financing documentation for compliance with internal credit approval procedures, covering $50M+ in corporate credit facilities with zero regulatory non-compliance errors.',
      'Extracted and validated credit facility, guarantee, and stakeholder data from financial documents.',
      'Maintained accurate records within internal compliance systems.',
      'Monitored closing deadlines, processed bank transfers, and executed pre-closing controls.',
      'Identified and resolved data discrepancies across internal databases, reducing data reconciliation errors by 25% and decreasing turnaround times for complex escalations.',
      'Collaborated on process improvement initiatives, identifying operational bottlenecks and implementing workflows that saved the team approximately 5 hours per week.',
    ],
    tags: ['Python'],
  },
  {
    title: 'Mathematics and French Instructor',
    subtitle: 'StarTutoring',
    dates: 'Feb 2026 – Present',
    place: 'Montreal, Quebec',
    logo: './logos/startutoring.jpg',
    bullets: [
      'Developed tailored lesson plans to support individual learning objectives.',
      'Simplified complex concepts to improve comprehension and academic confidence.',
      'Prepared students for exams and assessments through targeted instruction.',
      'Tracked student progress and adapted teaching strategies to improve outcomes.',
    ],
  },
  {
    title: 'Fiscal Control and Audit Intern',
    subtitle: 'Revenu Québec',
    dates: 'May 2026 – Aug 2026',
    place: 'Montreal, Quebec',
    logo: './logos/revenu-quebec.png',
    bullets: [
      'Reviewed and processed 250+ legal, tax, and authorization documents, ensuring strict compliance with provincial tax regulations.',
      'Validated taxpayer and legal representative files while ensuring data accuracy.',
      'Identified and resolved 40+ data inconsistencies, significantly mitigating compliance risks and boosting file reliability across internal databases.',
      'Collaborated with internal teams to accelerate the processing of legal mandates and resolve cases.',
      'Contributed to operational efficiency through data-driven projects and continuous improvement.',
    ],
  },
  {
    title: 'Biology Research Assistant',
    subtitle: 'Concordia University',
    dates: 'Jan 2025 – Jun 2025',
    place: 'Montreal, Quebec',
    logo: './logos/concordia.png',
    bullets: [
      'Analyzed insect specimens and documented observations from biological experiments.',
      'Compiled and managed a dataset of roughly 500 samples, utilizing a Python-based algorithmic database to streamline data entry and integrity.',
      'Identified and classified insect specimens using standard taxonomic methods.',
      'Maintained laboratory equipment and prepared materials required for research activities.',
    ],
    tags: ['Python'],
  },
];

export const projects = [
  {
    title: 'Feline',
    subtitle: 'This portfolio: an interactive 3D cat bakery',
    dates: '2026',
    image: './previews/Day.jpg',
    imageNight: './previews/Night.jpg',
    bullets: [
      'A lavender watermill bakery with nine animated cats, modelled in Blender and rendered live in the browser with three.js.',
      'Baked lighting, Draco-compressed geometry and a 2D version keep it fast on every device.',
    ],
    tags: ['Blender', 'three.js', 'JavaScript', 'WebGL'],
    links: { github: 'https://github.com/Hannah-Ilieva/feline-portfolio' },
  },
  {
    title: 'BookTok Bestie',
    subtitle: 'Local-first reading tracker and book discovery app',
    dates: '2026',
    image: './previews/projects/booktok-bestie.svg',
    imageFit: 'contain', imageBg: '#F5EFE7',
    bullets: [
      'Tracks reading status, progress, ratings, reviews and stats, with search across Open Library and Google Books.',
      'Local semantic search and transparent recommendations that show their reasons and score weights.',
      'Migrates the original SQLite shelf into a local PostgreSQL catalog running in Docker.',
    ],
    tags: ['Python', 'Streamlit', 'PostgreSQL', 'SQLite', 'Docker'],
    links: { github: 'https://github.com/Hannah-Ilieva/booktok-bestie' },
  },
  {
    title: 'Mortality Patterns Explorer',
    subtitle: 'Historical NHANES mortality patterns with SQL and machine learning',
    dates: '2026',
    image: './previews/projects/mortality-explorer.png',
    imagePosition: 'top',
    bullets: [
      'Joins CDC/NCHS NHANES 1999–2018 survey files to the Linked Mortality File and models death within five years of interview.',
      'Survey-weighted, interpretable scikit-learn models with a privacy-conscious Streamlit dashboard.',
      'DuckDB pipeline, data dictionary and automated tests in CI.',
    ],
    tags: ['Python', 'SQL', 'DuckDB', 'scikit-learn', 'Streamlit'],
    links: { github: 'https://github.com/Hannah-Ilieva/mortality-patterns-explorer' },
  },
  {
    title: 'The Last Light',
    subtitle: 'Co-op Roblox survival horror game',
    dates: '2026',
    image: '',
    bullets: [
      'A 1–6 player night-forest game: gather glowing mushrooms while the music plays, then race to a safe light before the blackout, when a creature hunts anyone left in the dark.',
      'Four-phase round loop (gather, warning, blackout, release) with power-up mushrooms, survival bonuses and a wardrobe.',
      'Built in Luau with Rojo for desktop, mobile and controller.',
    ],
    tags: ['Roblox', 'Luau', 'Roblox Studio'],
    links: { github: 'https://github.com/Hannah-Ilieva/TheLastLight' },
  },
];

// Competitions & hackathons: shown as cards. imageSlot reserves a photo spot;
// replace it with  image: './previews/competitions/name.jpg'  once you have the photo,
// or with  images: [{ src, alt }, …]  for a gallery (see the FIAM entry).
export const competitions = [
  {
    title: 'McGill-FIAM Asset Management Hackathon',
    subtitle: 'International Finalist · Team QUARCC Purple',
    dates: 'Sep 2026 – Nov 2026',
    // Several photos: the first is the card picture; selecting it opens a gallery.
    images: [
      { src: './previews/competitions/fiam-presenting.jpg', alt: 'Presenting with a microphone at the McGill-FIAM hackathon finals', position: '50% 30%' },
      { src: './previews/competitions/fiam-pitch.jpg', alt: 'Team QUARCC Purple pitching “A Market-Neutral Fund Built for AI Crowding” to the judges' },
      { src: './previews/competitions/fiam-downtown.jpg', alt: 'Team QUARCC Purple walking through downtown Montreal on finals day' },
      { src: './previews/competitions/fiam-audience.jpg', alt: 'Finalists and guests in the audience at the McGill-FIAM Asset Management Hackathon' },
    ],
    bullets: [
      'Selected as 1 of 10 finalists against teams from Canada, the US, and Europe, pitching a $1B market-neutral fund to 12 judges including senior investors from BlackRock and Fidelity.',
      'Optimized 300 stocks via E-LASSO, LightGBM, and cvxpy for a 4.21 Sortino, 0.52% Ulcer Index, and 0.01 beta.',
      'Ran 8 local Gemma 4 LLM agents to read filings, find hidden risks, and simulate how AI investors crowd trades.',
      'Shipped a TypeScript, React, and WebGL website explaining our fund with a 3D tour and an AI-narrated film.',
    ],
    tags: ['Python', 'LightGBM', 'TypeScript', 'React', 'WebGL'],
  },
  {
    title: 'MASSA Actuarial Case Competition',
    subtitle: '2nd Place Finalist',
    dates: 'Jan 2026',
    images: [
      { src: './previews/competitions/massa-team.jpg', alt: 'The team beside the MASSA banner at the actuarial case competition', position: '50% 38%' },
      { src: './previews/competitions/massa-coverage.jpg', alt: 'Presenting the coverage exclusions of the power-outage insurance product' },
      { src: './previews/competitions/massa-problem.jpg', alt: 'Presenting the problem: rising power-outage risk for Montreal student tenants' },
      { src: './previews/competitions/massa-judges.jpg', alt: 'The team answering questions from the judges' },
      { src: './previews/competitions/massa-audience.jpg', alt: 'Students in the audience at the MASSA Actuarial Case Competition' },
    ],
    logo: './logos/massa.png',
    bullets: [
      'Developed an insurance concept for Montreal student tenants facing prolonged power outages.',
      'Researched outage exposure and claim assumptions, calculated a proposed premium from expected benefit costs, and presented the pricing analysis and coverage design to judges.',
    ],
  },
  {
    title: 'ASNA Actuarial Case Competition',
    subtitle: 'Top 16 Nationally',
    dates: 'Oct 2026 – Present',
    bullets: [
      'Modeled death risk for 10,000 insurance clients in Python and scikit-learn, finishing 5th of 56 teams in Round 1.',
      'Trained an interpretable logistic regression ensemble that beat gradient boosting in 95 of 100 cross-validation runs.',
    ],
    tags: ['Python', 'scikit-learn'],
  },
];

export const activities = [
  {
    title: 'Quantitative Analyst',
    subtitle: 'Quantitative Research and Competitions Club (QUARCC)',
    dates: 'Sep 2026 – Present',
    place: 'Montreal, Quebec',
    logo: './logos/quarcc.png',
    bullets: [
      'Architecting HeapStreet, a C++ quant platform pitting players against 12 AI rivals in 470+ algorithmic challenges.',
      'Trading in the Global Market Making Games, a competition of 1,400+ students from 49 societies in 16 countries.',
      'Discussing quant research with 25+ members in weekly meetings, from market making to machine learning.',
    ],
    tags: ['C++'],
  },
  {
    title: 'Communications Department Internal Member',
    subtitle: 'Mathematics, Actuarial and Statistics Student Association',
    dates: 'Oct 2025 – Jun 2026',
    place: 'Montreal, Quebec',
    logo: './logos/massa.png',
    bullets: [
      'Served as a key liaison between the student population and actuarial/finance firms to facilitate professional networking and engagement.',
      'Managed corporate social media channels and Linktree; designed promotional marketing assets and newsletters using Canva to increase campus outreach.',
    ],
    tags: ['Canva'],
  },
];

export const volunteer = [
  {
    title: 'Hospital Volunteer',
    subtitle: 'Donald Berman Maimonides Geriatric Centre',
    dates: 'May 2024 – Aug 2024',
    place: 'Montreal, Quebec',
    logo: './logos/maimonides.png',
    bullets: [
      'Provided dedicated patient care support by assisting residents during meal times and ensuring a safe, comfortable environment.',
      'Fostered strong community engagement and elevated resident morale through active interpersonal communication, recreational activities, and event accompaniment.',
    ],
  },
];

export const skills = [
  { group: 'Languages', items: ['Python', 'C++', 'R'] },
  { group: 'Data & ML', items: ['PyTorch', 'scikit-learn', 'Pandas', 'NumPy', 'XGBoost', 'LightGBM'] },
  { group: 'Developer Tools', items: ['Git', 'GitHub', 'VS Code', 'Visual Studio', 'PyCharm'] },
  { group: 'Office', items: ['Microsoft 365', 'Excel (VLOOKUP, macros)', 'Word', 'PowerPoint'] },
];
