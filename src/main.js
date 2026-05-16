import './style.css'

const dropZone = document.getElementById('dropZone');
const fileInput = document.getElementById('resumeUpload');
const analyzeBtn = document.getElementById('analyzeBtn');
const targetRoleInput = document.getElementById('targetRole');
const fileInfo = document.getElementById('fileInfo');
const fileNameDisplay = document.getElementById('fileName');
const removeFileBtn = document.getElementById('removeFile');
const resultsSection = document.getElementById('results');
const loadingOverlay = document.getElementById('loadingOverlay');

let selectedFile = null;

// Event Listeners
dropZone.addEventListener('click', () => fileInput.click());

dropZone.addEventListener('dragover', (e) => {
  e.preventDefault();
  dropZone.classList.add('drag-over');
});

dropZone.addEventListener('dragleave', () => {
  dropZone.classList.remove('drag-over');
});

dropZone.addEventListener('drop', (e) => {
  e.preventDefault();
  dropZone.classList.remove('drag-over');
  const files = e.dataTransfer.files;
  if (files.length > 0) {
    handleFile(files[0]);
  }
});

fileInput.addEventListener('change', (e) => {
  if (e.target.files.length > 0) {
    handleFile(e.target.files[0]);
  }
});

removeFileBtn.addEventListener('click', () => {
  selectedFile = null;
  fileInput.value = '';
  fileInfo.classList.add('hidden');
  dropZone.classList.remove('hidden');
  updateSubmitBtn();
});

targetRoleInput.addEventListener('input', updateSubmitBtn);

analyzeBtn.addEventListener('click', analyzeResume);

function handleFile(file) {
  const validTypes = ['application/pdf', 'application/vnd.openxmlformats-officedocument.wordprocessingml.document'];
  if (!validTypes.includes(file.type)) {
    alert('Please upload a PDF or DOCX file.');
    return;
  }
  
  if (file.size > 5 * 1024 * 1024) {
    alert('File size exceeds 5MB limit.');
    return;
  }

  selectedFile = file;
  fileNameDisplay.textContent = file.name;
  fileInfo.classList.remove('hidden');
  dropZone.classList.add('hidden');
  updateSubmitBtn();
}

function updateSubmitBtn() {
  analyzeBtn.disabled = !(selectedFile && targetRoleInput.value.trim());
}

async function analyzeResume() {
  if (!selectedFile || !targetRoleInput.value) return;

  const formData = new FormData();
  formData.append('file', selectedFile);
  formData.append('role', targetRoleInput.value);

  loadingOverlay.classList.remove('hidden');
  resultsSection.classList.add('hidden');

  try {
    const response = await fetch('http://127.0.0.1:8000/analyze', {
      method: 'POST',
      body: formData
    });

    if (!response.ok) {
      throw new Error('Analysis failed. Please try again.');
    }

    const data = await response.json();
    displayResults(data);
  } catch (error) {
    console.error(error);
    alert('Error connecting to backend. Make sure the server is running.');
  } finally {
    loadingOverlay.classList.add('hidden');
  }
}

function displayResults(data) {
  resultsSection.classList.remove('hidden');
  
  // Overall Score
  document.getElementById('scoreBadge').textContent = `${data.score}%`;

  // Formatting Score
  document.getElementById('formattingScore').textContent = data.formatting_score;
  document.getElementById('formattingProgress').style.width = `${data.formatting_score}%`;

  // Keyword Score
  document.getElementById('keywordScore').textContent = data.keyword_score;
  document.getElementById('keywordProgress').style.width = `${data.keyword_score}%`;

  // Readability Score
  document.getElementById('readabilityScore').textContent = data.readability_score;
  document.getElementById('readabilityProgress').style.width = `${data.readability_score}%`;

  // Impact Score
  document.getElementById('impactScore').textContent = data.impact_score;
  document.getElementById('impactProgress').style.width = `${data.impact_score}%`;

  // Summary
  document.getElementById('atsSummary').textContent = data.ats_summary;

  // Detailed Evaluation
  const evaluation = data.detailed_evaluation;
  document.getElementById('evalClarity').textContent = evaluation.clarity;
  document.getElementById('evalStructure').textContent = evaluation.structure;
  document.getElementById('evalGrammar').textContent = evaluation.grammar;
  document.getElementById('evalAchievements').textContent = evaluation.achievements;
  document.getElementById('evalTech').textContent = evaluation.technical_skills;
  document.getElementById('evalImpact').textContent = evaluation.measurable_impact;
  document.getElementById('evalVerbs').textContent = evaluation.action_verbs;
  document.getElementById('evalFormat').textContent = evaluation.formatting_consistency;

  // Categorized Keywords
  const cats = data.missing_keywords;
  renderTags('catTech', cats.technical_skills);
  renderTags('catTools', cats.tools);
  renderTags('catVerbs', cats.action_verbs);
  renderTags('catCerts', cats.certifications);

  // Improvements
  const improvementsList = document.getElementById('improvementsList');
  improvementsList.innerHTML = '';
  data.improvements.forEach(item => {
    const li = document.createElement('li');
    li.textContent = item;
    improvementsList.appendChild(li);
  });

  // Final Verdict
  document.getElementById('recruiterImpression').textContent = data.recruiter_impression;
  document.getElementById('hiringProb').textContent = `${data.hiring_probability}%`;
  
  renderList('sectionsAdd', data.sections_to_add);
  renderList('sectionsRemove', data.sections_to_remove);

  // Bullet Points
  const bulletContainer = document.getElementById('optimizedBullets');
  bulletContainer.innerHTML = '';
  data.bullet_points.forEach(bp => {
    const comparison = document.createElement('div');
    comparison.className = 'bullet-pair animate-up';
    comparison.innerHTML = `
      <div class="before">
        <h4>Before</h4>
        <p>"${bp.before}"</p>
      </div>
      <div class="after">
        <h4>After</h4>
        <p>"${bp.after}"</p>
      </div>
    `;
    bulletContainer.appendChild(comparison);
  });

  // Smooth scroll to results
  resultsSection.scrollIntoView({ behavior: 'smooth' });
}

function renderTags(containerId, tags) {
  const container = document.getElementById(containerId);
  container.innerHTML = '';
  if (!tags || tags.length === 0) {
    container.innerHTML = '<span class="text-muted" style="font-size: 0.8rem">None detected</span>';
    return;
  }
  tags.forEach(word => {
    const span = document.createElement('span');
    span.className = 'tag';
    span.textContent = word;
    container.appendChild(span);
  });
}

function renderList(containerId, items) {
  const container = document.getElementById(containerId);
  container.innerHTML = '';
  if (!items || items.length === 0) {
    container.innerHTML = '<li>None suggested</li>';
    return;
  }
  items.forEach(text => {
    const li = document.createElement('li');
    li.textContent = text;
    container.appendChild(li);
  });
}
