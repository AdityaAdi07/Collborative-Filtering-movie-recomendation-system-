const API_BASE_URL = 'http://localhost:5000';

// DOM elements
const movieInput = document.getElementById('movieInput');
const recommendBtn = document.getElementById('recommendBtn');
const evaluateBtn = document.getElementById('evaluateBtn');
const recommendationResults = document.getElementById('recommendationResults');
const evaluationResults = document.getElementById('evaluationResults');
const loadingOverlay = document.getElementById('loadingOverlay');

// Cinematic sound effects
function playCinematicSound(frequency = 440, duration = 100, type = 'sine') {
    try {
        const audioContext = new (window.AudioContext || window.webkitAudioContext)();
        const oscillator = audioContext.createOscillator();
        const gainNode = audioContext.createGain();
        
        oscillator.connect(gainNode);
        gainNode.connect(audioContext.destination);
        
        oscillator.frequency.value = frequency;
        oscillator.type = type;
        
        gainNode.gain.setValueAtTime(0.1, audioContext.currentTime);
        gainNode.gain.exponentialRampToValueAtTime(0.01, audioContext.currentTime + duration / 1000);
        
        oscillator.start(audioContext.currentTime);
        oscillator.stop(audioContext.currentTime + duration / 1000);
    } catch (e) {
        // Silently fail if audio context is not available
    }
}

// Utility functions
function showLoading() {
    loadingOverlay.classList.add('show');
    playCinematicSound(800, 200, 'sine');
}

function hideLoading() {
    loadingOverlay.classList.remove('show');
    playCinematicSound(600, 150, 'sine');
}

function showError(element, message) {
    element.innerHTML = `
        <div class="error">
            <div style="color: #ffcccc; font-family: 'Oswald', sans-serif; font-size: 1.2rem; margin-bottom: 10px; text-transform: uppercase;">
                ⚠️ Error
            </div>
            ${message}
        </div>
    `;
    playCinematicSound(200, 300, 'sawtooth');
}

function clearResults(element) {
    element.innerHTML = '';
}

function showSuccess(element, message) {
    element.innerHTML = `
        <div class="success">
            <div style="color: #ccffcc; font-family: 'Oswald', sans-serif; font-size: 1.2rem; margin-bottom: 10px; text-transform: uppercase;">
                ✅ Success
            </div>
            ${message}
        </div>
    `;
    playCinematicSound(1000, 100, 'sine');
}

// Typewriter effect for dramatic text
function typewriterEffect(element, text, speed = 50) {
    element.innerHTML = '';
    let i = 0;
    const timer = setInterval(() => {
        if (i < text.length) {
            element.innerHTML += text.charAt(i);
            i++;
        } else {
            clearInterval(timer);
        }
    }, speed);
}

// Recommendation functionality
async function getRecommendations() {
    const movieName = movieInput.value.trim();
    
    if (!movieName) {
        showError(recommendationResults, 'Please enter a movie title to discover similar films.');
        return;
    }
    
    showLoading();
    clearResults(recommendationResults);
    
    try {
        const response = await fetch(`${API_BASE_URL}/recommend`, {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json',
            },
            body: JSON.stringify({
                movie_name: movieName,
                top_n: 5
            })
        });
        
        const data = await response.json();
        
        if (!response.ok) {
            throw new Error(data.error || 'Failed to get recommendations');
        }
        
        displayRecommendations(data);
        
    } catch (error) {
        console.error('Error:', error);
        showError(recommendationResults, `Unable to process your request: ${error.message}`);
    } finally {
        hideLoading();
    }
}

function displayRecommendations(data) {
    const { input_movie, recommendations } = data;
    
    if (recommendations.length === 0) {
        recommendationResults.innerHTML = `
            <div class="no-results">
                <div style="font-family: 'Oswald', sans-serif; font-size: 1.2rem; margin-bottom: 15px; color: #ffd700; text-transform: uppercase;">
                    🎬 No Matches Found
                </div>
                <p>We couldn't find any recommendations for "${input_movie}".</p>
                <p style="margin-top: 10px;">Try a different movie title or check our featured collections above.</p>
            </div>
        `;
        return;
    }
    
    let html = `
        <div class="success">
            <div style="font-family: 'Oswald', sans-serif; font-size: 1.2rem; margin-bottom: 15px; color: #ccffcc; text-transform: uppercase;">
                🎭 Recommendations Found
            </div>
            <strong>Based on your love for "${input_movie}":</strong>
        </div>
    `;
    
    recommendations.forEach((rec, index) => {
        const confidence = (rec.score * 100).toFixed(1);
        const confidenceLevel = confidence >= 80 ? 'Excellent' : confidence >= 60 ? 'Good' : 'Fair';
        
        html += `
            <div class="recommendation-item">
                <h3>${index + 1}. ${rec.title}</h3>
                <div class="score">
                    <span style="color: #ffd700; font-weight: bold;">${confidenceLevel} Match:</span> 
                    ${confidence}% confidence
                </div>
            </div>
        `;
    });
    
    recommendationResults.innerHTML = html;
    playCinematicSound(1200, 150, 'sine');
}

// Evaluation functionality
async function evaluateModel() {
    showLoading();
    clearResults(evaluationResults);
    
    try {
        const response = await fetch(`${API_BASE_URL}/evaluate`, {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json',
            }
        });
        
        const data = await response.json();
        
        if (!response.ok) {
            throw new Error(data.error || 'Failed to evaluate model');
        }
        
        displayEvaluationMetrics(data.metrics);
        
    } catch (error) {
        console.error('Error:', error);
        showError(evaluationResults, `Unable to analyze model performance: ${error.message}`);
    } finally {
        hideLoading();
    }
}

function displayEvaluationMetrics(metrics) {
    const { precision, recall, f1_score, total_samples } = metrics;
    
    const html = `
        <div class="success">
            <div style="font-family: 'Oswald', sans-serif; font-size: 1.2rem; margin-bottom: 15px; color: #ccffcc; text-transform: uppercase;">
                📊 Analysis Complete
            </div>
            <strong>AI Performance Evaluation Results:</strong>
        </div>
        <div class="metrics-grid">
            <div class="metric-card">
                <h3>Precision</h3>
                <div class="value">${(precision * 100).toFixed(1)}%</div>
                <div class="label">How accurate our positive predictions are</div>
            </div>
            <div class="metric-card">
                <h3>Recall</h3>
                <div class="value">${(recall * 100).toFixed(1)}%</div>
                <div class="label">How well we find all relevant movies</div>
            </div>
            <div class="metric-card">
                <h3>F1 Score</h3>
                <div class="value">${(f1_score * 100).toFixed(1)}%</div>
                <div class="label">Balanced measure of precision and recall</div>
            </div>
            <div class="metric-card">
                <h3>Data Points</h3>
                <div class="value">${total_samples.toLocaleString()}</div>
                <div class="label">Movies analyzed for this evaluation</div>
            </div>
        </div>
    `;
    
    evaluationResults.innerHTML = html;
    playCinematicSound(1400, 200, 'sine');
}

// Event listeners
recommendBtn.addEventListener('click', getRecommendations);
evaluateBtn.addEventListener('click', evaluateModel);

// Allow Enter key to trigger recommendations
movieInput.addEventListener('keypress', function(e) {
    if (e.key === 'Enter') {
        getRecommendations();
    }
});

// Add cinematic typing effect
movieInput.addEventListener('keydown', function() {
    playCinematicSound(400, 50, 'sine');
});

// Check API health on page load
async function checkAPIHealth() {
    try {
        const response = await fetch(`${API_BASE_URL}/health`);
        const data = await response.json();
        
        if (data.model_loaded) {
            console.log('✅ System Online - AI Model Loaded');
            showSystemStatus('System Online - AI Ready', 'success');
        } else {
            console.warn('⚠️ System Online - AI Model Not Loaded');
            showSystemStatus('System Online - AI Loading...', 'warning');
        }
    } catch (error) {
        console.error('❌ System Offline:', error);
        showSystemStatus('System Offline - Check Connection', 'error');
        showError(recommendationResults, 'Unable to connect to the recommendation server. Please ensure the Flask backend is running.');
        showError(evaluationResults, 'Unable to connect to the evaluation server. Please ensure the Flask backend is running.');
    }
}

// Show system status notification
function showSystemStatus(message, type) {
    const statusDiv = document.createElement('div');
    statusDiv.style.cssText = `
        position: fixed;
        top: 20px;
        right: 20px;
        background: ${type === 'success' ? 'linear-gradient(145deg, rgba(0,100,0,0.9), rgba(0,128,0,0.8))' : 
                    type === 'warning' ? 'linear-gradient(145deg, rgba(255,165,0,0.9), rgba(255,140,0,0.8))' : 
                    'linear-gradient(145deg, rgba(139,0,0,0.9), rgba(178,34,34,0.8))'};
        color: white;
        padding: 15px 20px;
        border-radius: 8px;
        font-family: 'Oswald', sans-serif;
        font-size: 0.9rem;
        font-weight: 600;
        z-index: 1000;
        box-shadow: 0 5px 15px rgba(0,0,0,0.3);
        border: 2px solid ${type === 'success' ? '#00ff00' : type === 'warning' ? '#ffa500' : '#ff0000'};
        animation: slideInRight 0.5s ease-out;
    `;
    statusDiv.innerHTML = `🎬 ${message}`;
    document.body.appendChild(statusDiv);
    
    setTimeout(() => {
        statusDiv.style.animation = 'slideOutRight 0.5s ease-in forwards';
        setTimeout(() => statusDiv.remove(), 500);
    }, 3000);
}

// Add CSS animations
const style = document.createElement('style');
style.textContent = `
    @keyframes slideInRight {
        from { transform: translateX(100%); opacity: 0; }
        to { transform: translateX(0); opacity: 1; }
    }
    
    @keyframes slideOutRight {
        from { transform: translateX(0); opacity: 1; }
        to { transform: translateX(100%); opacity: 0; }
    }
    
    @keyframes fadeInUp {
        from { 
            opacity: 0; 
            transform: translateY(30px); 
        }
        to { 
            opacity: 1; 
            transform: translateY(0); 
        }
    }
    
    .recommendation-item {
        animation: fadeInUp 0.6s ease-out;
    }
    
    .metric-card {
        animation: fadeInUp 0.6s ease-out;
    }
`;
document.head.appendChild(style);

// Add movie search suggestions
function addSearchSuggestions() {
    const suggestions = [
        'The Godfather', 'Inception', 'Pulp Fiction', 'The Dark Knight', 'Forrest Gump',
        'The Matrix', 'Goodfellas', 'The Shawshank Redemption', 'Fight Club', 'Titanic',
        'Star Wars', 'The Lord of the Rings', 'Avatar', 'Jurassic Park', 'Back to the Future'
    ];
    
    const suggestionContainer = document.createElement('div');
    suggestionContainer.id = 'suggestions';
    suggestionContainer.style.cssText = `
        position: absolute;
        top: 100%;
        left: 0;
        right: 0;
        background: linear-gradient(145deg, rgba(0,0,0,0.95), rgba(20,20,20,0.98));
        border: 2px solid #8b0000;
        border-top: none;
        border-radius: 0 0 8px 8px;
        max-height: 200px;
        overflow-y: auto;
        z-index: 1000;
        display: none;
    `;
    
    suggestions.forEach(suggestion => {
        const item = document.createElement('div');
        item.textContent = suggestion;
        item.style.cssText = `
            padding: 12px 20px;
            cursor: pointer;
            color: #f5f5f5;
            font-family: 'Crimson Text', serif;
            border-bottom: 1px solid #333;
            transition: all 0.3s ease;
        `;
        
        item.addEventListener('mouseenter', function() {
            this.style.background = 'rgba(255, 215, 0, 0.1)';
            this.style.color = '#ffd700';
        });
        
        item.addEventListener('mouseleave', function() {
            this.style.background = 'transparent';
            this.style.color = '#f5f5f5';
        });
        
        item.addEventListener('click', function() {
            movieInput.value = suggestion;
            suggestionContainer.style.display = 'none';
            getRecommendations();
        });
        
        suggestionContainer.appendChild(item);
    });
    
    movieInput.parentNode.style.position = 'relative';
    movieInput.parentNode.appendChild(suggestionContainer);
    
    // Show suggestions on focus
    movieInput.addEventListener('focus', function() {
        if (this.value.length === 0) {
            suggestionContainer.style.display = 'block';
        }
    });
    
    // Hide suggestions when clicking outside
    document.addEventListener('click', function(e) {
        if (!movieInput.contains(e.target) && !suggestionContainer.contains(e.target)) {
            suggestionContainer.style.display = 'none';
        }
    });
    
    // Filter suggestions as user types
    movieInput.addEventListener('input', function() {
        const value = this.value.toLowerCase();
        const items = suggestionContainer.children;
        
        for (let item of items) {
            if (item.textContent.toLowerCase().includes(value)) {
                item.style.display = 'block';
            } else {
                item.style.display = 'none';
            }
        }
        
        suggestionContainer.style.display = value.length > 0 ? 'block' : 'none';
    });
}

// Add cinematic particle effect
function createParticleEffect() {
    const particleContainer = document.createElement('div');
    particleContainer.style.cssText = `
        position: fixed;
        top: 0;
        left: 0;
        width: 100%;
        height: 100%;
        pointer-events: none;
        z-index: 1;
        overflow: hidden;
    `;
    document.body.appendChild(particleContainer);
    
    function createParticle() {
        const particle = document.createElement('div');
        particle.style.cssText = `
            position: absolute;
            width: 2px;
            height: 2px;
            background: #ffd700;
            border-radius: 50%;
            opacity: 0.6;
            animation: float 8s linear infinite;
        `;
        
        particle.style.left = Math.random() * 100 + '%';
        particle.style.animationDelay = Math.random() * 8 + 's';
        
        particleContainer.appendChild(particle);
        
        setTimeout(() => {
            particle.remove();
        }, 8000);
    }
    
    // Create particles periodically
    setInterval(createParticle, 2000);
}

// Add floating animation
const floatStyle = document.createElement('style');
floatStyle.textContent = `
    @keyframes float {
        0% {
            transform: translateY(100vh) rotate(0deg);
            opacity: 0;
        }
        10% {
            opacity: 0.6;
        }
        90% {
            opacity: 0.6;
        }
        100% {
            transform: translateY(-100px) rotate(360deg);
            opacity: 0;
        }
    }
`;
document.head.appendChild(floatStyle);

// Add keyboard shortcuts
document.addEventListener('keydown', function(e) {
    // Ctrl/Cmd + Enter to get recommendations
    if ((e.ctrlKey || e.metaKey) && e.key === 'Enter') {
        e.preventDefault();
        getRecommendations();
    }
    
    // Escape to clear results
    if (e.key === 'Escape') {
        clearResults(recommendationResults);
        clearResults(evaluationResults);
        movieInput.value = '';
        movieInput.focus();
    }
    
    // Ctrl/Cmd + E to evaluate model
    if ((e.ctrlKey || e.metaKey) && e.key === 'e') {
        e.preventDefault();
        evaluateModel();
    }
});

// Add movie rating display
function addMovieRating(movieTitle) {
    // This would typically fetch from an API, but for demo purposes:
    const ratings = {
        'The Godfather': 9.2,
        'Inception': 8.8,
        'Pulp Fiction': 8.9,
        'The Dark Knight': 9.0,
        'Forrest Gump': 8.8
    };
    
    return ratings[movieTitle] || 'N/A';
}

// Add loading animation for individual recommendation items
function animateRecommendationItems() {
    const items = document.querySelectorAll('.recommendation-item');
    items.forEach((item, index) => {
        item.style.opacity = '0';
        item.style.transform = 'translateX(-50px)';
        
        setTimeout(() => {
            item.style.transition = 'all 0.6s ease-out';
            item.style.opacity = '1';
            item.style.transform = 'translateX(0)';
        }, index * 150);
    });
}

// Enhanced error handling with retry functionality
function showErrorWithRetry(element, message, retryFunction) {
    element.innerHTML = `
        <div class="error">
            <div style="color: #ffcccc; font-family: 'Oswald', sans-serif; font-size: 1.2rem; margin-bottom: 10px; text-transform: uppercase;">
                ⚠️ Error
            </div>
            ${message}
            <div style="margin-top: 15px;">
                <button onclick="${retryFunction}" style="
                    background: linear-gradient(135deg, #8b0000, #dc143c);
                    color: #ffd700;
                    border: 2px solid #ffd700;
                    padding: 10px 20px;
                    border-radius: 6px;
                    cursor: pointer;
                    font-family: 'Oswald', sans-serif;
                    font-weight: 600;
                    text-transform: uppercase;
                    transition: all 0.3s ease;
                " onmouseover="this.style.transform='scale(1.05)'" onmouseout="this.style.transform='scale(1)'">
                    Retry
                </button>
            </div>
        </div>
    `;
}

// Add smooth scrolling for better UX
function smoothScrollTo(element) {
    element.scrollIntoView({
        behavior: 'smooth',
        block: 'center'
    });
}

// Initialize the app
document.addEventListener('DOMContentLoaded', function() {
    // Add startup delay for dramatic effect
    setTimeout(() => {
        checkAPIHealth();
        addSearchSuggestions();
        createParticleEffect();
    }, 500);
    
    // Add some cinematic flair to the page
    document.title = '🎬 Movie Recommender System - Discover Your Next Favorite Film';
    
    // Add loading animation to cards
    const cards = document.querySelectorAll('.card');
    cards.forEach((card, index) => {
        card.style.opacity = '0';
        card.style.transform = 'translateY(50px)';
        setTimeout(() => {
            card.style.transition = 'all 0.8s ease-out';
            card.style.opacity = '1';
            card.style.transform = 'translateY(0)';
        }, index * 200);
    });
    
    // Add welcome message
    setTimeout(() => {
        showSystemStatus('Welcome to Movie Recommender System!', 'success');
    }, 1000);
});