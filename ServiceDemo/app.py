from flask import Flask, request, render_template_string
import redis
import json
from datetime import datetime

app = Flask(__name__)

# Connect to Redis
redis_client = redis.Redis(host='redis-service', port=6379, decode_responses=True)

HTML_TEMPLATE = '''
<!DOCTYPE html>
<html>
<head>
    <title>Kubernetes Core Concepts</title>
    <style>
        body {
            font-family: Arial, sans-serif;
            max-width: 800px;
            margin: 50px auto;
            padding: 20px;
            background-color: #f5f5f5;
        }
        .container {
            background-color: white;
            padding: 30px;
            border-radius: 10px;
            box-shadow: 0 2px 10px rgba(0,0,0,0.1);
        }
        h1 {
            color: #326ce5;
            text-align: center;
        }
        .form-group {
            margin-bottom: 20px;
        }
        label {
            display: block;
            margin-bottom: 5px;
            font-weight: bold;
            color: #333;
        }
        input[type="text"], textarea {
            width: 100%;
            padding: 10px;
            border: 1px solid #ddd;
            border-radius: 5px;
            box-sizing: border-box;
            font-size: 14px;
        }
        textarea {
            min-height: 100px;
            resize: vertical;
        }
        button {
            background-color: #326ce5;
            color: white;
            padding: 12px 30px;
            border: none;
            border-radius: 5px;
            cursor: pointer;
            font-size: 16px;
            width: 100%;
        }
        button:hover {
            background-color: #2558c7;
        }
        .concepts-list {
            margin-top: 30px;
        }
        .concept-item {
            background-color: #f9f9f9;
            padding: 15px;
            margin-bottom: 10px;
            border-left: 4px solid #326ce5;
            border-radius: 5px;
        }
        .concept-title {
            font-weight: bold;
            color: #326ce5;
            margin-bottom: 5px;
        }
        .concept-desc {
            color: #555;
            margin-bottom: 5px;
        }
        .concept-time {
            font-size: 12px;
            color: #999;
        }
        .success-message {
            background-color: #d4edda;
            color: #155724;
            padding: 10px;
            border-radius: 5px;
            margin-bottom: 20px;
        }
    </style>
</head>
<body>
    <div class="container">
        <h1>🚀 Kubernetes Core Concepts</h1>
        
        {% if success %}
        <div class="success-message">✓ Concept saved successfully!</div>
        {% endif %}
        
        <form method="POST" action="/">
            <div class="form-group">
                <label for="concept">Concept Name:</label>
                <input type="text" id="concept" name="concept" placeholder="e.g., Pod, Service, Deployment" required>
            </div>
            
            <div class="form-group">
                <label for="description">Description:</label>
                <textarea id="description" name="description" placeholder="Enter concept description..." required></textarea>
            </div>
            
            <button type="submit">Submit Concept</button>
        </form>
        
        <div class="concepts-list">
            <h2>Stored Concepts ({{ count }})</h2>
            {% for item in concepts %}
            <div class="concept-item">
                <div class="concept-title">{{ item.concept }}</div>
                <div class="concept-desc">{{ item.description }}</div>
                <div class="concept-time">Added: {{ item.timestamp }}</div>
            </div>
            {% endfor %}
            
            {% if count == 0 %}
            <p style="text-align: center; color: #999;">No concepts stored yet. Add your first one!</p>
            {% endif %}
        </div>
    </div>
</body>
</html>
'''

@app.route('/', methods=['GET', 'POST'])
def index():
    success = False
    
    if request.method == 'POST':
        concept = request.form.get('concept')
        description = request.form.get('description')
        
        if concept and description:
            # Create a unique key for each concept
            timestamp = datetime.now().strftime('%Y-%m-%d %H:%M:%S')
            concept_data = {
                'concept': concept,
                'description': description,
                'timestamp': timestamp
            }
            
            # Store in Redis using a list
            redis_client.lpush('k8s_concepts', json.dumps(concept_data))
            success = True
    
    # Retrieve all concepts
    concepts = []
    try:
        concept_count = redis_client.llen('k8s_concepts')
        if concept_count > 0:
            for i in range(concept_count):
                concept_json = redis_client.lindex('k8s_concepts', i)
                if concept_json:
                    concepts.append(json.loads(concept_json))
    except Exception as e:
        print(f"Error retrieving concepts: {e}")
    
    return render_template_string(HTML_TEMPLATE, concepts=concepts, count=len(concepts), success=success)

@app.route('/health')
def health():
    return {'status': 'healthy', 'redis': 'connected' if redis_client.ping() else 'disconnected'}

if __name__ == '__main__':
    app.run(host='0.0.0.0', port=5000, debug=True)
