"""
Web UI Output - Layer 6
=======================
Web interface untuk Talos menggunakan Flask/Gradio (Fase 2).
"""

import logging
from typing import Optional

logger = logging.getLogger(__name__)


class WebUI:
    """
    Web UI untuk Talos.
    Menyediakan interface web untuk berinteraksi dengan Talos.
    """
    
    def __init__(self):
        self.app = None
        self.is_running = False
    
    def start_flask(self, host: str = "0.0.0.0", port: int = 5000):
        """Start Flask web server"""
        try:
            from flask import Flask, render_template, request, jsonify
            
            self.app = Flask(__name__, template_folder="../../templates")
            
            @self.app.route("/")
            def index():
                return render_template("index.html")
            
            @self.app.route("/api/chat", methods=["POST"])
            def chat():
                data = request.json
                message = data.get("message", "")
                # TODO: Integrasi dengan Talos engine
                return jsonify({"response": "Fitur chat via web sedang dalam pengembangan"})
            
            logger.info(f"Starting Flask server on {host}:{port}")
            self.app.run(host=host, port=port, debug=False)
            self.is_running = True
            
        except ImportError:
            logger.warning("Flask tidak terinstall. Install dengan: pip install flask")
        except Exception as e:
            logger.error(f"Flask start error: {e}")
    
    def start_gradio(self):
        """Start Gradio interface"""
        try:
            import gradio as gr
            
            def respond(message, history):
                # TODO: Integrasi dengan Talos engine
                return f"Talos: '{message}' - Fitur sedang dalam pengembangan"
            
            iface = gr.ChatInterface(
                respond,
                title="Talos AI Assistant",
                description="Asisten AI cerdas untuk berbagai kebutuhan",
            )
            
            logger.info("Starting Gradio interface")
            iface.launch(share=False)
            self.is_running = True
            
        except ImportError:
            logger.warning("Gradio tidak terinstall. Install dengan: pip install gradio")
        except Exception as e:
            logger.error(f"Gradio start error: {e}")
