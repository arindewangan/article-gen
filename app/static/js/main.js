// HISTORY LOGIC
async function loadHistory() {
    const list = document.getElementById('historyList');
    if (!list) return;

    try {
        const res = await fetch('/api/v1/history');
        const items = await res.json();

        if (items.length === 0) {
            list.innerHTML = '<tr><td colspan="5" style="padding:1rem; text-align:center;">No history found.</td></tr>';
            return;
        }

        list.innerHTML = items.map(item => `
            <tr style="border-bottom: 1px solid #eee;">
                <td style="padding: 0.5rem; color: #666;">${item.timestamp}</td>
                <td style="padding: 0.5rem; font-weight: 500;">${item.topic}</td>
                <td style="padding: 0.5rem;">${item.profile_name || '-'}</td>
                <td style="padding: 0.5rem;">
                    <span style="padding: 2px 6px; border-radius: 4px; font-size: 0.8rem; background: ${item.status === 'Published' ? '#dcfce7' : '#fee2e2'}; color: ${item.status === 'Published' ? '#166534' : '#991b1b'};">
                        ${item.status}
                    </span>
                </td>
                <td style="padding: 0.5rem;">
                    ${item.url && item.url.startsWith('http') ? `<a href="${item.url}" target="_blank" style="color: blue; text-decoration: underline;">View</a>` : '-'}
                </td>
            </tr>
        `).join('');

    } catch (e) {
        console.error("History error:", e);
        list.innerHTML = `<tr><td colspan="5" style="color:red; padding:1rem;">Error loading history</td></tr>`;
    }
}

// Navigation helpers or shared logic could go here

// UI Logic: Toggle Stack Configs
function toggleStackConfig() {
    const stack = document.getElementById('p_stack').value;
    document.querySelectorAll('.stack-config').forEach(el => el.classList.remove('active'));
    if (stack) {
        const target = document.getElementById(`config-${stack}`);
        if (target) target.classList.add('active');
    }
}

function toggleTemplateConfig() {
    const isChecked = document.getElementById('ftp_use_template').checked;
    const container = document.getElementById('ftp_template_container');
    container.style.display = isChecked ? 'block' : 'none';
}


// PROFILES PAGE LOGIC
let allMockProfiles = []; // Store locally for edit access

async function loadProfilesList() {
    const container = document.getElementById('profilesList');
    if (!container) return;

    try {
        const res = await fetch('/api/v1/profiles');
        const profiles = await res.json();
        allMockProfiles = profiles;

        if (profiles.length === 0) {
            container.innerHTML = '<p style="color: #666;">No connections found. Create one above.</p>';
            return;
        }

        container.innerHTML = profiles.map(p => `
            <div style="border-bottom: 1px solid #eee; padding: 1rem 0; display: flex; justify-content: space-between; align-items: center;">
                <div>
                    <strong>${p.name}</strong>
                    <div style="font-size: 0.85rem; color: #666;">${p.url} (${p.tech_stack})</div>
                </div>
                <div style="display: flex; gap: 0.5rem;">
                    <button class="btn-secondary" style="padding: 0.4rem 0.8rem; font-size: 0.8rem;" onclick="editProfile('${p.id}')">Edit</button>
                    <button class="btn-secondary" style="padding: 0.4rem 0.8rem; font-size: 0.8rem; background: #dc2626;" onclick="deleteProfile('${p.id}')">Delete</button>
                </div>
            </div>
        `).join('');
    } catch (e) {
        container.innerHTML = `<p style="color: red;">Error loading profiles: ${e}</p>`;
    }
}

async function deleteProfile(id) {
    if (!confirm("Are you sure you want to delete this profile?")) return;
    try {
        await fetch(`/api/v1/profiles/${id}`, { method: 'DELETE' });
        loadProfilesList();
    } catch (e) { alert("Error deleting: " + e); }
}

function editProfile(id) {
    const p = allMockProfiles.find(x => x.id === id);
    if (!p) return;

    document.getElementById('p_id').value = p.id;
    document.getElementById('p_name').value = p.name;
    document.getElementById('p_url').value = p.url;
    document.getElementById('p_stack').value = p.tech_stack;

    toggleStackConfig(); // Show relevant fields

    // Populate specific fields
    if (p.tech_stack === 'wordpress') {
        document.getElementById('wp_user').value = p.credentials.username || '';
        document.getElementById('wp_pass').value = p.credentials.password || '';
    } else if (p.tech_stack === 'html') {
        document.getElementById('ftp_user').value = p.credentials.username || '';
        document.getElementById('ftp_pass').value = p.credentials.password || '';
        document.getElementById('ftp_protocol').value = p.media_config.method || 'ftp';
        document.getElementById('ftp_host').value = p.media_config.host || '';
        document.getElementById('ftp_port').value = p.media_config.port || '';
        document.getElementById('ftp_dir').value = p.media_config.target_dir || '';
        document.getElementById('ftp_url_base').value = p.media_config.public_url_base || '';

        if (p.template) {
            document.getElementById('ftp_use_template').checked = true;
            document.getElementById('ftp_template').value = p.template;
            toggleTemplateConfig();
        } else {
            document.getElementById('ftp_use_template').checked = false;
            document.getElementById('ftp_template').value = '';
            toggleTemplateConfig();
        }
    } else if (p.tech_stack === 'custom_api') {
        const keys = Object.keys(p.credentials);
        if (keys.length > 0) {
            document.getElementById('api_header_key').value = keys[0];
            document.getElementById('api_header_val').value = p.credentials[keys[0]];
        }
    }

    const btn = document.querySelector('#profileForm button[type="submit"]');
    if (btn) btn.textContent = "Update Connection Profile";

    window.scrollTo({ top: 0, behavior: 'smooth' });
}

const profileForm = document.getElementById('profileForm');
if (profileForm) {
    profileForm.onsubmit = async (e) => {
        e.preventDefault();
        const stack = document.getElementById('p_stack').value;
        if (!stack) {
            alert("Please select a Tech Stack");
            return;
        }

        const idField = document.getElementById('p_id').value;
        const baseData = {
            id: idField || crypto.randomUUID(),
            name: document.getElementById('p_name').value,
            url: document.getElementById('p_url').value,
            tech_stack: stack,
            credentials: {},
            media_config: {}
        };

        if (stack === 'wordpress') {
            baseData.credentials = {
                username: document.getElementById('wp_user').value,
                password: document.getElementById('wp_pass').value
            };
        } else if (stack === 'html') {
            baseData.credentials = {
                username: document.getElementById('ftp_user').value,
                password: document.getElementById('ftp_pass').value
            };
            baseData.media_config = {
                method: document.getElementById('ftp_protocol').value,
                host: document.getElementById('ftp_host').value,
                port: document.getElementById('ftp_port').value,
                target_dir: document.getElementById('ftp_dir').value,
                public_url_base: document.getElementById('ftp_url_base').value
            };
            baseData.template = document.getElementById('ftp_template').value;
        } else if (stack === 'custom_api') {
            const key = document.getElementById('api_header_key').value;
            const val = document.getElementById('api_header_val').value;
            if (key) {
                baseData.credentials = { [key]: val };
            }
        }

        try {
            const res = await fetch('/api/v1/profiles', {
                method: 'POST',
                headers: { 'Content-Type': 'application/json' },
                body: JSON.stringify(baseData)
            });
            const json = await res.json();

            const resultBox = document.getElementById('createResult');
            resultBox.style.display = 'block';
            resultBox.innerHTML = `<strong>Success!</strong> Profile saved.`;
            resultBox.className = 'result-box';

            loadProfilesList();
            profileForm.reset();
            document.getElementById('p_id').value = ""; // Reset ID
            document.querySelector('#profileForm button[type="submit"]').textContent = "Save Connection Profile";
        } catch (err) {
            alert("Error creating profile: " + err);
        }
    };
}

// ANALYZE TEMPLATE
async function analyzeTemplate() {
    const url = document.getElementById('template_source_url').value || document.getElementById('p_url').value;
    if (!url) {
        alert("Please enter a Template Source URL (or Main Website URL).");
        return;
    }

    const btn = document.querySelector('button[onclick="analyzeTemplate()"]');

    const originalText = btn.textContent;
    btn.textContent = 'Analyzing... (This uses AI)';
    btn.disabled = true;

    try {
        const res = await fetch('/api/v1/analyze-template', {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify({ url: url })
        });
        const json = await res.json();

        if (json.status === 'success') {
            document.getElementById('ftp_template').value = json.template;
        } else {
            alert("Analysis failed: " + json.message);
        }
    } catch (e) {
        alert("Error: " + e);
    } finally {
        btn.textContent = originalText;
        btn.disabled = false;
    }
}

// TEST CONNECTION LOGIC
async function testConnection() {
    const stack = document.getElementById('p_stack').value;
    if (!stack) {
        alert("Please select a Tech Stack");
        return;
    }

    const testBtn = document.querySelector('button[onclick="testConnection()"]');
    const originalText = testBtn.textContent;
    testBtn.textContent = 'Testing...';
    testBtn.disabled = true;

    const resultBox = document.getElementById('testResult');
    resultBox.style.display = 'none';

    const baseData = {
        id: "test-temp",
        name: "Test",
        url: document.getElementById('p_url').value,
        tech_stack: stack,
        credentials: {},
        media_config: {}
    };

    if (stack === 'wordpress') {
        baseData.credentials = {
            username: document.getElementById('wp_user').value,
            password: document.getElementById('wp_pass').value
        };
    } else if (stack === 'html') {
        baseData.credentials = {
            username: document.getElementById('ftp_user').value,
            password: document.getElementById('ftp_pass').value
        };
        baseData.media_config = {
            method: document.getElementById('ftp_protocol').value,
            host: document.getElementById('ftp_host').value,
            port: document.getElementById('ftp_port').value
        };
    } else if (stack === 'custom_api') {
        const key = document.getElementById('api_header_key').value;
        const val = document.getElementById('api_header_val').value;
        if (key) {
            baseData.credentials = { [key]: val };
        }
    }

    try {
        const res = await fetch('/api/v1/verify-connection', {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify(baseData)
        });
        const json = await res.json();

        resultBox.style.display = 'block';
        if (json.status === 'success') {
            resultBox.className = 'result-box';
            resultBox.innerHTML = `<strong>Success:</strong> ${json.message}`;
        } else {
            resultBox.className = 'result-box error';
            resultBox.innerHTML = `<strong>Failed:</strong> ${json.message}`;
        }
    } catch (err) {
        resultBox.style.display = 'block';
        resultBox.className = 'result-box error';
        resultBox.textContent = 'Network Error: ' + err;
    } finally {
        testBtn.textContent = originalText;
        testBtn.disabled = false;
    }
}

// POST PAGE LOGIC
async function loadProfilesDropdown() {
    const select = document.getElementById('g_profile');
    if (!select) return;

    try {
        const res = await fetch('/api/v1/profiles');
        const profiles = await res.json();

        select.innerHTML = '<option value="">Select a Connection...</option>';
        profiles.forEach(p => {
            const opt = document.createElement('option');
            opt.value = p.id;
            opt.textContent = `${p.name} (${p.tech_stack})`;
            select.appendChild(opt);
        });
    } catch (e) { console.error(e); }
}

const generateForm = document.getElementById('generateForm');
if (generateForm) {
    generateForm.onsubmit = async (e) => {
        e.preventDefault();
        const btn = e.target.querySelector('button');
        const originalText = btn.textContent;
        btn.textContent = 'Generating & Publishing... (Please Wait)';
        btn.disabled = true;

        const resultBox = document.getElementById('generateResult');
        resultBox.style.display = 'none';

        const data = {
            profile_id: document.getElementById('g_profile').value,
            topic: document.getElementById('g_topic').value,
            description: document.getElementById('g_desc').value,
            keywords: document.getElementById('g_keywords').value.split(',').map(s => s.trim()).filter(s => s),
            category: document.getElementById('g_category').value,
            tags: document.getElementById('g_tags').value.split(',').map(s => s.trim()).filter(s => s),
            backlinks: document.getElementById('g_backlinks').value.split('\n').map(s => s.trim()).filter(s => s),
            instructions: document.getElementById('g_instructions').value,
            draft: document.getElementById('g_draft').checked,
            enable_research: document.getElementById('g_research').checked,
            enable_image: document.getElementById('g_image').checked
        };

        try {
            const res = await fetch('/api/v1/posts', {
                method: 'POST',
                headers: { 'Content-Type': 'application/json' },
                body: JSON.stringify(data)
            });

            const json = await res.json();

            resultBox.style.display = 'block';
            if (res.ok) {
                resultBox.className = 'result-box';
                resultBox.innerHTML = `
                    <h3>Completed</h3>
                    <p><strong>Status:</strong> ${json.publish_info.status}</p>
                    <p><strong>URL:</strong> <a href="${json.publish_info.url}" target="_blank">${json.publish_info.url}</a></p>
                    <details>
                        <summary>View SEO Details</summary>
                        <pre>${JSON.stringify(json.seo_info, null, 2)}</pre>
                    </details>
                `;
            } else {
                resultBox.className = 'result-box error';
                resultBox.innerHTML = `<strong>Error:</strong> ${json.detail || 'Request failed'}`;
            }
        } catch (err) {
            resultBox.style.display = 'block';
            resultBox.className = 'result-box error';
            resultBox.textContent = 'Network Error: ' + err;
        } finally {
            btn.textContent = originalText;
            btn.disabled = false;
        }
    };
}
