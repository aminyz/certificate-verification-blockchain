let currentTab = 'tx';

function switchTab(tab) {
    currentTab = tab;
    document.querySelectorAll('.tab-btn').forEach(btn => btn.classList.remove('active'));
    document.querySelectorAll('.tab-content').forEach(content => content.style.display = 'none');
    
    if (tab === 'tx') {
        document.querySelector('.tab-btn:nth-child(1)').classList.add('active');
        document.getElementById('txTab').style.display = 'block';
    } else {
        document.querySelector('.tab-btn:nth-child(2)').classList.add('active');
        document.getElementById('certTab').style.display = 'block';
    }
    
    document.getElementById('resultSection').style.display = 'none';
}

document.getElementById('verifyByTx').addEventListener('submit', async function(e) {
    e.preventDefault();
    const txHash = document.getElementById('tx_hash').value;
    await verifyCertificate({ tx: txHash });
});

document.getElementById('verifyByCert').addEventListener('submit', async function(e) {
    e.preventDefault();
    const certId = document.getElementById('cert_id').value;
    await verifyCertificate({ cert_id: certId });
});

async function verifyCertificate(params) {
    const loading = document.getElementById('loadingSection');
    const result = document.getElementById('resultSection');
    
    loading.style.display = 'block';
    result.style.display = 'none';
    
    try {
        let url;
        if (params.tx) {
            url = `http://127.0.0.1:8000/api/verify/?tx=${params.tx}`;
        } else {
            url = `http://127.0.0.1:8000/api/verify/${params.cert_id}/`;
        }
        
        const response = await fetch(url);
        const data = await response.json();
        
        if (data.verified) {
            result.innerHTML = `
                <div class="result-success">
                    <div class="result-icon">✅</div>
                    <h2>مدرک معتبر است!</h2>
                    <p style="margin:15px 0;">این مدرک در بلاک‌چین ثبت شده و معتبر می‌باشد</p>
                    
                    <div style="background:rgba(0,0,0,0.2);border-radius:12px;padding:20px;margin-top:20px;text-align:right;">
                        <div class="detail-item">
                            <span class="detail-label">نام دانشجو</span>
                            <span class="detail-value">${data.blockchain_data.student_name}</span>
                        </div>
                        <div class="detail-item">
                            <span class="detail-label">نوع مدرک</span>
                            <span class="detail-value">${data.blockchain_data.degree_type}</span>
                        </div>
                        <div class="detail-item">
                            <span class="detail-label">تاریخ صدور</span>
                            <span class="detail-value">${data.blockchain_data.issue_date}</span>
                        </div>
                        <div class="detail-item">
                            <span class="detail-label">مؤسسه</span>
                            <span class="detail-value">${data.blockchain_data.institution}</span>
                        </div>
                    </div>
                </div>
            `;
        } else {
            result.innerHTML = `
                <div class="result-failed">
                    <div class="result-icon">❌</div>
                    <h2>مدرک نامعتبر است!</h2>
                    <p style="margin:15px 0;">${data.message || 'این مدرک در بلاک‌چین یافت نشد'}</p>
                </div>
            `;
        }
        
        loading.style.display = 'none';
        result.style.display = 'block';
        result.scrollIntoView({ behavior: 'smooth' });
        
    } catch (error) {
        loading.style.display = 'none';
        alert('خطا در استعلام. مطمئن شوید بک‌اند اجراست.');
    }
}

// چک کردن پارامتر tx در URL
window.addEventListener('DOMContentLoaded', () => {
    const urlParams = new URLSearchParams(window.location.search);
    const tx = urlParams.get('tx');
    if (tx) {
        document.getElementById('tx_hash').value = tx;
        switchTab('tx');
        document.getElementById('verifyByTx').requestSubmit();
    }
});