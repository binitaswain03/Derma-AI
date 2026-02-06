/* ================================
   DERMAAI – INTERACTIVE LOGIC
=============================== */

document.addEventListener("DOMContentLoaded", function () {
    // 1. Mobile Menu Toggle
    const menu = document.querySelector('#menu-bar');
    const nav = document.querySelector('.nav');

    if (menu && nav) {
        menu.addEventListener('click', () => {
            nav.classList.toggle('active');
            menu.classList.toggle('fa-times');
        });

        // Close menu on link click (for mobile)
        nav.querySelectorAll('a').forEach(link => {
            link.addEventListener('click', () => {
                nav.classList.remove('active');
                menu.classList.remove('fa-times');
            });
        });
    }

    // 2. Scroll Reveal Animation
    const reveals = document.querySelectorAll('.reveal');

    const revealOnScroll = () => {
        const windowHeight = window.innerHeight;
        const revealPoint = 150;

        reveals.forEach(el => {
            const revealTop = el.getBoundingClientRect().top;
            if (revealTop < windowHeight - revealPoint) {
                el.classList.add('active');
            }
        });
    };

    window.addEventListener('scroll', revealOnScroll);
    revealOnScroll(); // Initial check

    // 3. Header Scroll Effect
    const header = document.querySelector('header');
    window.addEventListener('scroll', () => {
        if (window.scrollY > 50) {
            header.style.padding = '10px 0';
            header.style.boxShadow = '0 10px 30px rgba(0,0,0,0.1)';
        } else {
            header.style.padding = '15px 0';
            header.style.boxShadow = 'none';
        }
    });

    // 4. Report Download Persistence Logic
    const reportBtn = document.getElementById('nav-download-report');
    if (reportBtn) {
        // Check if we just came from a prediction (URL has report params)
        const urlParams = new URLSearchParams(window.location.search);
        if (urlParams.has('name') && urlParams.get('score')) {
            const reportData = {
                name: urlParams.get('name'),
                age: urlParams.get('age'),
                gender: urlParams.get('gender'),
                disease_id: urlParams.get('disease_id') || window.location.pathname.split('/').pop(),
                img: urlParams.get('img'),
                score: urlParams.get('score')
            };
            localStorage.setItem('lastDermaReport', JSON.stringify(reportData));
        }

        // Try to load report from localStorage
        const storedReport = localStorage.getItem('lastDermaReport');
        if (storedReport) {
            const data = JSON.parse(storedReport);
            if (reportBtn) {
                reportBtn.classList.remove('disabled-link');
                reportBtn.classList.add('active-report');

                // Generate the download link
                const downloadUrl = `/download-report?name=${encodeURIComponent(data.name)}&age=${data.age}&gender=${data.gender}&disease_id=${data.disease_id}&img=${data.img}&score=${data.score}`;
                reportBtn.href = downloadUrl;

                // Add a small notification dot if not already on the guide page with this report
                if (!window.location.search.includes('score=')) {
                    reportBtn.innerHTML = 'Download Report <span class="position-absolute top-0 start-100 translate-middle p-1 bg-danger border border-light rounded-circle" style="width: 10px; height: 10px;"></span>';
                    reportBtn.style.position = 'relative';
                }
            }
        }
    }
});



