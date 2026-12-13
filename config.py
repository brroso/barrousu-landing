# Edite aqui as informações do site.

SITE_NAME = "barrousu"
DOMAIN = "barrousu.dev"
BIO = "Escrevo, faço jogos e música."

# Links de perfil no rodapé da página /music/ (pode deixar vazio: MUSIC_LINKS = [])
# Os vídeos/músicas em si ficam em content/music.txt
MUSIC_LINKS = [
    ("Spotify", "https://open.spotify.com/artist/SEU_ID"),
    ("YouTube", "https://www.youtube.com/@SEU_CANAL"),
]

# Seu perfil no itch.io (link no rodapé da página /gamedev/)
ITCH_PROFILE = "https://barrousu.itch.io/"

# Usado só se a variável de ambiente ITCH_API_KEY não existir
# (por exemplo, quando você gera o site no seu PC sem a chave).
GAMES_FALLBACK = [
    # {"title": "Meu Jogo", "url": "https://seu_usuario.itch.io/meu-jogo",
    #  "cover": "https://...png", "text": "Descrição curta"},
]
