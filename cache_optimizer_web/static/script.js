// Global variables
let sessionId = 'session_' + Date.now();
let cacheState = [];
let stats = { hits: 0, misses: 0, total: 0 };
let isDarkMode = false;

// Fun facts array
const funFacts = [
    "Cache memory is like your phone's recent apps - it keeps frequently used data close for faster access!",
    "L1 cache is only 32KB but super fast - it can be accessed in just 1-2 CPU cycles!",
    "A cache miss can be 100x slower than a cache hit - that's why good caching is crucial!",
    "Your CPU has multiple cache levels: L1, L2, and L3, each getting larger but slower.",
    "Modern processors spend up to 50% of their transistors on cache memory!",
    "Cache algorithms like LRU and LFU help decide which data to keep when space runs out.",
    "The principle of locality means programs tend to access the same data repeatedly.",
    "Cache hit rates above 90% are considered excellent in most applications!",
    "Your browser uses caching too - that's why websites load faster on repeat visits!",
    "Database systems use buffer pools, which are essentially large caches for disk data."
];

let currentFactIndex = 0;

// Initialize cache visualization
function initializeCacheVisualization(capacity, targetId = 'cacheVisualization') {
    const container = document.getElementById(targetId);
    container.innerHTML = '';
    
    for (let i = 0; i < capacity; i++) {
        const slot = document.createElement('div');
        slot.className = 'cache-slot bg-gray-100 border-2 border-dashed border-gray-300 rounded-xl p-4 text-center min-h-[80px] flex items-center justify-center';
        slot.innerHTML = `
            <div class="text-gray-400">
                <i class="fas fa-plus text-2xl mb-2"></i>
                <div class="text-xs">Empty Slot</div>
            </div>
        `;
        container.appendChild(slot);
    }
}

// Initialize cache on backend
async function initializeCache(size, algorithm, hashStrategy) {
    try {
        const response = await fetch('/api/init_cache', {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json',
            },
            body: JSON.stringify({
                size: size,
                algorithm: algorithm,
                session_id: sessionId,
                ...(algorithm === 'hashing' && hashStrategy ? { hash_strategy: hashStrategy } : {})
            })
        });
        
        if (response.ok) {
            console.log('Cache initialized successfully');
            rotateFunFact(); // Start rotating fun facts
        }
    } catch (error) {
        console.error('Error initializing cache:', error);
    }
}

// Handle app clicks
document.addEventListener('DOMContentLoaded', function() {
    const appIcons = document.querySelectorAll('.app-icon');
    
    if (!window.compareMode) {
        appIcons.forEach(icon => {
            icon.addEventListener('click', function() {
                const appName = this.dataset.app;
                accessApp(appName);
                
                // Add click animation
                this.style.transform = 'scale(0.95)';
                setTimeout(() => {
                    this.style.transform = 'scale(1)';
                }, 150);
            });
        });
    }
    
    // Dark mode toggle
    document.getElementById('darkModeToggle').addEventListener('click', toggleDarkMode);
    
    // Reset button
    document.getElementById('resetBtn').addEventListener('click', resetSimulation);
});

// Access app function
async function accessApp(appName) {
    try {
        const response = await fetch('/api/access_app', {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json',
            },
            body: JSON.stringify({
                app_name: appName,
                session_id: sessionId
            })
        });
        
        if (response.ok) {
            const result = await response.json();
            updateCacheVisualization(result);
            addLogEntry(result.message, result.cache_hit);
            updateStats(result.cache_hit);
            updateProgressBar(result.cache_usage, result.max_capacity);
        }
    } catch (error) {
        console.error('Error accessing app:', error);
    }
}

// Update cache visualization
function updateCacheVisualization(result, targetId = 'cacheVisualization') {
    const container = document.getElementById(targetId);
    if (!container) return;
    const slots = container.querySelectorAll('.cache-slot');
    const cacheState = result.cache_state;
    
    // Clear all slots first
    slots.forEach((slot, index) => {
        if (index < cacheState.length) {
            // Populate with app
            const appName = cacheState[index];
            const appInfo = getAppInfo(appName);
            
            slot.innerHTML = `
                <div class="text-center">
                    <i class="${appInfo.icon} text-2xl mb-2" style="color: ${appInfo.color}"></i>
                    <div class="text-xs font-semibold text-gray-700">${appName}</div>
                </div>
            `;
            slot.className = 'cache-slot bg-white border-2 border-gray-200 rounded-xl p-4 text-center min-h-[80px] flex items-center justify-center shadow-sm fade-in';
        } else {
            // Empty slot
            slot.innerHTML = `
                <div class="text-gray-400">
                    <i class="fas fa-plus text-2xl mb-2"></i>
                    <div class="text-xs">Empty Slot</div>
                </div>
            `;
            slot.className = 'cache-slot bg-gray-100 border-2 border-dashed border-gray-300 rounded-xl p-4 text-center min-h-[80px] flex items-center justify-center';
        }
    });
}

// Get app info (icon and color)
function getAppInfo(appName) {
    const appData = {
        'Instagram': { icon: 'fab fa-instagram', color: '#E4405F' },
        'YouTube': { icon: 'fab fa-youtube', color: '#FF0000' },
        'WhatsApp': { icon: 'fab fa-whatsapp', color: '#25D366' },
        'Facebook': { icon: 'fab fa-facebook', color: '#1877F2' },
        'Discord': { icon: 'fab fa-discord', color: '#7289DA' },
        'Snapchat': { icon: 'fab fa-snapchat', color: '#FFFC00' },
        'Twitter': { icon: 'fab fa-twitter', color: '#1DA1F2' },
        'Spotify': { icon: 'fab fa-spotify', color: '#1DB954' },
        'Netflix': { icon: 'fas fa-film', color: '#E50914' },
        'Zoom': { icon: 'fas fa-video', color: '#2D8CFF' }
    };
    
    return appData[appName] || { icon: 'fas fa-mobile-alt', color: '#6B7280' };
}

// Add log entry
function addLogEntry(message, isHit) {
    const logContainer = document.getElementById('activityLog');
    
    // Remove placeholder if it exists
    const placeholder = logContainer.querySelector('.text-gray-500');
    if (placeholder) {
        placeholder.remove();
    }
    
    const entry = document.createElement('div');
    entry.className = `log-entry p-3 rounded-lg ${isHit ? 'bg-green-50 border-l-4 border-green-400' : 'bg-red-50 border-l-4 border-red-400'}`;
    entry.innerHTML = `
        <div class="text-sm ${isHit ? 'text-green-800' : 'text-red-800'}">${message}</div>
        <div class="text-xs text-gray-500 mt-1">${new Date().toLocaleTimeString()}</div>
    `;
    
    logContainer.insertBefore(entry, logContainer.firstChild);
    
    // Keep only last 10 entries
    while (logContainer.children.length > 10) {
        logContainer.removeChild(logContainer.lastChild);
    }
}

// Update statistics
function updateStats(isHit) {
    stats.total++;
    if (isHit) {
        stats.hits++;
    } else {
        stats.misses++;
    }
    
    const hitRate = stats.total > 0 ? Math.round((stats.hits / stats.total) * 100) : 0;
    
    document.getElementById('quickResponses').textContent = stats.hits;
    document.getElementById('slowFetches').textContent = stats.misses;
    document.getElementById('hitRate').textContent = hitRate + '%';
}

// Update progress bar
function updateProgressBar(used, max) {
    const percentage = (used / max) * 100;
    const progressBar = document.getElementById('progressBar');
    progressBar.style.width = percentage + '%';
    
    document.getElementById('cacheUsed').textContent = used;
    document.getElementById('cacheMax').textContent = max;
    
    // Change color based on usage
    if (percentage < 50) {
        progressBar.className = 'progress-bar bg-gradient-to-r from-green-400 to-green-500 h-full rounded-full';
    } else if (percentage < 80) {
        progressBar.className = 'progress-bar bg-gradient-to-r from-yellow-400 to-orange-500 h-full rounded-full';
    } else {
        progressBar.className = 'progress-bar bg-gradient-to-r from-red-400 to-red-500 h-full rounded-full';
    }
}

// Rotate fun facts
function rotateFunFact() {
    setInterval(() => {
        currentFactIndex = (currentFactIndex + 1) % funFacts.length;
        const factElement = document.getElementById('funFact');
        factElement.style.opacity = '0';
        
        setTimeout(() => {
            factElement.textContent = funFacts[currentFactIndex];
            factElement.style.opacity = '1';
        }, 300);
    }, 8000); // Change every 8 seconds
}

// Toggle dark mode
function toggleDarkMode() {
    isDarkMode = !isDarkMode;
    const body = document.body;
    const toggle = document.getElementById('darkModeToggle');
    
    if (isDarkMode) {
        body.classList.add('dark-mode');
        toggle.innerHTML = '<i class="fas fa-sun text-yellow-400"></i>';
    } else {
        body.classList.remove('dark-mode');
        toggle.innerHTML = '<i class="fas fa-moon text-gray-600"></i>';
    }
}

// Reset simulation
function resetSimulation() {
    if (confirm('Are you sure you want to reset the simulation?')) {
        location.reload();
    }
}
