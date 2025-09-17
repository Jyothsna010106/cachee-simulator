from flask import Flask, render_template, request, jsonify
from cache_algorithms import LRUCache, LFUCache, FIFOCache, RandomCache, ClockCache, HashingCache
import json

app = Flask(__name__)

# Global cache instances
cache_instances = {}

@app.route('/')
def home():
    """Home page for selecting cache configuration"""
    return render_template('index.html')

@app.route('/simulate')
def simulate():
    """Main simulation page"""
    cache_size = request.args.get('size', 4, type=int)
    algorithm = request.args.get('algorithm', 'lru')
    hash_strategy = request.args.get('hash_strategy', 'direct')
    compare = request.args.get('compare', default=0, type=int) == 1
    algorithm2 = request.args.get('algorithm2', 'lfu')
    cache_size2 = request.args.get('size2', cache_size, type=int)
    hash_strategy2 = request.args.get('hash_strategy2', 'direct')

    return render_template(
        'simulate.html',
        cache_size=cache_size,
        algorithm=algorithm,
        hash_strategy=hash_strategy,
        compare=compare,
        algorithm2=algorithm2,
        cache_size2=cache_size2,
        hash_strategy2=hash_strategy2
    )

@app.route('/api/init_cache', methods=['POST'])
def init_cache():
    """Initialize a new cache instance"""
    data = request.json
    cache_size = data.get('size', 4)
    algorithm = data.get('algorithm', 'lru')
    hash_strategy = data.get('hash_strategy', 'direct')
    session_id = data.get('session_id', 'default')
    
    if algorithm == 'lru':
       cache_instances[session_id] = LRUCache(cache_size)
    elif algorithm == 'lfu':
       cache_instances[session_id] = LFUCache(cache_size)
    elif algorithm == 'fifo':
       cache_instances[session_id] = FIFOCache(cache_size)
    elif algorithm == 'random':
       cache_instances[session_id] = RandomCache(cache_size)
    elif algorithm == 'clock':
       cache_instances[session_id] = ClockCache(cache_size)
    elif algorithm == 'hashing':
       # Enforce hash strategy selection
       if not hash_strategy or hash_strategy not in ['direct', 'linear', 'quadratic', 'double']:
           return jsonify({'error': 'hash_strategy is required for hashing and must be one of direct, linear, quadratic, double'}), 400
       cache_instances[session_id] = HashingCache(cache_size, strategy=hash_strategy)
    else:
       return jsonify({'error': 'Unknown algorithm'}), 400
    
    return jsonify({
        'status': 'success',
        'cache_size': cache_size,
        'algorithm': algorithm,
        'hash_strategy': hash_strategy,
        'session_id': session_id
    })

@app.route('/api/access_app', methods=['POST'])
def access_app():
    """Access an app and update cache"""
    data = request.json
    app_name = data.get('app_name')
    session_id = data.get('session_id', 'default')
    
    if session_id not in cache_instances:
        return jsonify({'error': 'Cache not initialized'}), 400
    
    cache = cache_instances[session_id]
    result = cache.access(app_name)
    
    return jsonify({
        'app_name': app_name,
        'cache_hit': result['hit'],
        'cache_state': result['cache_state'],
        'evicted_app': result.get('evicted'),
        'cache_usage': len(result['cache_state']),
        'max_capacity': cache.capacity,
        'message': result['message']
    })

@app.route('/api/get_cache_state', methods=['GET'])
def get_cache_state():
    """Get current cache state"""
    session_id = request.args.get('session_id', 'default')
    
    if session_id not in cache_instances:
        return jsonify({'error': 'Cache not initialized'}), 400
    
    cache = cache_instances[session_id]
    return jsonify({
        'cache_state': cache.get_state(),
        'cache_usage': len(cache.get_state()),
        'max_capacity': cache.capacity
    })

if __name__ == '__main__':
    app.run(debug=True, host='0.0.0.0', port=5000)
