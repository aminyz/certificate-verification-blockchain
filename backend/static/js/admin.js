document.getElementById('certificateForm').addEventListener('submit', async function(e) {
    e.preventDefault();
    
    const loadingOverlay = document.getElementById('loadingOverlay');
    const resultCard = document.getElementById('resultCard');
    loadingOverlay.style.display = 'flex';
    resultCard.style.display = 'none';
    
    const formData = {
        certificate_id: document.getElementById('certificate_id').value,
        student_name: document.getElementById('student_name').value,
        degree_type: document.getElementById('degree_type').value,
        issue_date: document.getElementById('issue_date').value,
        institution: document.getElementById('institution').value,
        metadata_uri: document.getElementById('metadata_uri').value || ''
    };
    
    try {
        const response = await fetch('http://127.0.0.1:8000/api/certificates/', {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify(formData)
        });
        
        const data = await response.json();
        
        if (response.ok) {
            document.getElementById('qrImage').src = data.qr_code;
            document.getElementById('txHash').textContent = data.certificate.transaction_hash;
            
            const certDetails = document.getElementById('certDetails');
            certDetails.innerHTML = `
                <div class="detail-item">
                    <span class="detail-label">شماره مدرک</span>
                    <span class="detail-value">${data.certificate.certificate_id}</span>
                </div>
                <div class="detail-item">
                    <span class="detail-label">نام دانشجو</span>
                    <span class="detail-value">${data.certificate.student_name}</span>
                </div>
                <div class="detail-item">
                    <span class="detail-label">نوع مدرک</span>
                    <span class="detail-value">${data.certificate.degree_type}</span>
                </div>
                <div class="detail-item">
                    <span class="detail-label">تاریخ صدور</span>
                    <span class="detail-value">${data.certificate.issue_date}</span>
                </div>
                <div class="detail-item">
                    <span class="detail-label">مؤسسه</span>
                    <span class="detail-value">${data.certificate.institution}</span>
                </div>
            `;
            
            loadingOverlay.style.display = 'none';
            resultCard.style.display = 'block';
            resultCard.scrollIntoView({ behavior: 'smooth' });
            
            loadCertificates();
        } else {
            alert(data.error || 'خطا در ثبت مدرک');
            loadingOverlay.style.display = 'none';
        }
    } catch (error) {
        alert('خطا در ارتباط با سرور. مطمئن شوید بک‌اند و گاناش اجرا هستند.');
        loadingOverlay.style.display = 'none';
    }
});

function resetForm() {
    document.getElementById('certificateForm').reset();
    document.getElementById('resultCard').style.display = 'none';
    window.scrollTo({ top: 0, behavior: 'smooth' });
}

async function loadCertificates() {
    try {
        const response = await fetch('http://127.0.0.1:8000/api/certificates/list/');
        const data = await response.json();
        
        const container = document.getElementById('certificatesList');
        if (data.certificates.length === 0) {
            container.innerHTML = '<p style="text-align:center;color:#64748b;padding:40px;">هنوز مدرکی ثبت نشده است</p>';
            return;
        }
        
        container.innerHTML = data.certificates.map(cert => `
            <div class="cert-item">
                <div class="cert-item-info">
                    <h4>${cert.student_name}</h4>
                    <p>${cert.degree_type} | ${cert.institution}</p>
                    <p style="font-size:0.8em;color:#64748b;">شماره: ${cert.certificate_id}</p>
                </div>
                <span class="cert-badge">✅ ثبت شده</span>
            </div>
        `).join('');
    } catch (error) {
        console.error('Error loading certificates:', error);
    }
}

document.addEventListener('DOMContentLoaded', loadCertificates);