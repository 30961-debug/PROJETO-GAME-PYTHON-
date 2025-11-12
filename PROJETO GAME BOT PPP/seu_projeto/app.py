from http.server import SimpleHTTPRequestHandler, HTTPServer
import json
import urllib.request
import urllib.parse
import os

API_KEY = "AIzaSyBpp4mbVC1JoWQT8K6hEORX6Jp7WVxQ41Y"

class GameBotHandler(SimpleHTTPRequestHandler):
    
    def do_OPTIONS(self):
        """Handle CORS preflight"""
        self.send_response(200)
        self.send_header('Access-Control-Allow-Origin', '*')
        self.send_header('Access-Control-Allow-Methods', 'GET, POST, OPTIONS')
        self.send_header('Access-Control-Allow-Headers', 'Content-Type')
        self.end_headers()
    
    def do_GET(self):
        print(f"🔍 GET recebido: {self.path}")
        
        if self.path == '/' or self.path == '/index.html':
            self.serve_html()
        elif self.path == '/favicon.ico':
            self.serve_favicon()
        else:
            # Tenta servir arquivos estáticos
            try:
                super().do_GET()
            except Exception as e:
                print(f"❌ Erro no GET: {e}")
                self.send_error(404, "File not found")
    
    def serve_favicon(self):
        self.send_response(200)
        self.send_header('Content-type', 'image/x-icon')
        self.end_headers()
        # Ícone vazio
    
    def serve_html(self):
        try:
            self.send_response(200)
            self.send_header('Content-type', 'text/html; charset=utf-8')
            self.end_headers()
            
            if os.path.exists('index.html'):
                with open('index.html', 'rb') as file:
                    self.wfile.write(file.read())
                print("✅ HTML servido com sucesso")
            else:
                html = "<html><body><h1>GameBot</h1><p>Adicione index.html</p></body></html>"
                self.wfile.write(html.encode('utf-8'))
                
        except Exception as e:
            print(f"❌ Erro ao servir HTML: {e}")
            self.send_error(500, "Erro interno")
    
    def do_POST(self):
        print(f"📨 POST recebido para: {self.path}")
        
        # SEMPRE responde com CORS para POST
        self.send_response(200)
        self.send_header('Access-Control-Allow-Origin', '*')
        self.send_header('Access-Control-Allow-Methods', 'GET, POST, OPTIONS')
        self.send_header('Access-Control-Allow-Headers', 'Content-Type')
        self.send_header('Content-type', 'application/json; charset=utf-8')
        
        if self.path == '/perguntar':
            try:
                # Lê os dados da requisição
                content_length = int(self.headers.get('Content-Length', 0))
                print(f"📏 Content-Length: {content_length}")
                
                if content_length > 0:
                    post_data = self.rfile.read(content_length)
                    data = json.loads(post_data.decode('utf-8'))
                    
                    pergunta = data.get('pergunta', '')
                    print(f"🎯 Pergunta recebida: {pergunta}")
                    
                    # Processa a pergunta
                    resposta = self.chamar_gemini(pergunta)
                    print(f"🤖 Resposta gerada: {resposta}")
                    
                    # Envia a resposta
                    response_data = json.dumps({'resposta': resposta})
                    self.end_headers()
                    self.wfile.write(response_data.encode('utf-8'))
                    print("✅ Resposta enviada com sucesso")
                else:
                    error_msg = json.dumps({'resposta': 'Nenhuma pergunta recebida'})
                    self.end_headers()
                    self.wfile.write(error_msg.encode('utf-8'))
                    
            except Exception as e:
                print(f"❌ Erro no processamento: {e}")
                error_msg = json.dumps({'resposta': f'Erro interno: {str(e)}'})
                self.end_headers()
                self.wfile.write(error_msg.encode('utf-8'))
        else:
            # Para outras rotas POST, retorna erro 404
            print(f"❌ Rota POST não encontrada: {self.path}")
            self.send_response(404)
            error_msg = json.dumps({'erro': 'Rota não encontrada'})
            self.end_headers()
            self.wfile.write(error_msg.encode('utf-8'))
    
    def chamar_gemini(self, pergunta):
        """Chama a API do Gemini"""
        try:
            if not pergunta:
                return "❌ Por favor, faça uma pergunta sobre games!"
                
            url = f"https://generativelanguage.googleapis.com/v1beta/models/gemini-pro:generateContent?key={API_KEY}"
            
            data = {
                "contents": [{
                    "parts": [{
                        "text": f"Você é um expert em games. Responda em português de forma descontraída: {pergunta}"
                    }]
                }]
            }
            
            headers = {'Content-Type': 'application/json'}
            req = urllib.request.Request(
                url, 
                data=json.dumps(data).encode('utf-8'), 
                headers=headers,
                method='POST'
            )
            
            with urllib.request.urlopen(req, timeout=30) as response:
                result = json.loads(response.read().decode('utf-8'))
                return result['candidates'][0]['content']['parts'][0]['text']
                
        except Exception as e:
            return f"😅 Opa, deu um erro técnico! Tenta de novo! Erro: {str(e)}"

def run_server():
    port = 5500
    server_address = ('', port)
    httpd = HTTPServer(server_address, GameBotHandler)
    
    print('=' * 50)
    print(f'🚀 GameBot rodando em http://localhost:{port}')
    print(f'🎯 Certifique-se de acessar: http://localhost:{port}')
    print('=' * 50)
    
    try:
        httpd.serve_forever()
    except KeyboardInterrupt:
        print('\n👋 Servidor parado!')
    except Exception as e:
        print(f'❌ Erro no servidor: {e}')

if __name__ == '__main__':
    run_server()