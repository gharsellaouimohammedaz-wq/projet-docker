# QuickNotes

Application de notes conteneurisée : **Nginx** (reverse proxy) → **Flask** (API REST) → **PostgreSQL** (base de données), orchestrés par **Docker Compose**.

Auteur : Mohamed Aziz Gharsellaoui · ISITCom Hammam Sousse · 3e LM

## Structure

```
quicknotes/
├── docker-compose.yml        # les 3 services
├── .env.example              # modèle des identifiants (copier en .env)
├── nginx/default.conf        # redirige / vers web:5000
├── app/
│   ├── Dockerfile            # image de l'API
│   ├── requirements.txt
│   └── app.py                # routes /notes, /health et page web /
└── .devcontainer/            # pour lancer le projet dans GitHub Codespaces
```

## Lancer sans rien installer : GitHub Codespaces

1. Crée un dépôt sur GitHub (privé ou public), puis **Add file › Upload files** et dépose tout le contenu du dossier `quicknotes`.
2. Sur la page du dépôt : **Code › Codespaces › Create codespace on main**.
3. Attends que VS Code s'ouvre dans le navigateur (Docker y est déjà installé, et `.env` est créé automatiquement).
4. Dans le terminal :
   ```bash
   docker compose up -d --build
   ```
5. Ouvre l'onglet **Ports**, puis le port **8080** : la page QuickNotes s'affiche.
6. Pense à **arrêter le codespace** après la démo (le quota gratuit est compté en heures).

## Lancer sur une machine avec Docker

```bash
cp .env.example .env          # puis change le mot de passe
docker compose up -d --build
```

Puis ouvre http://localhost:8080

## Tester l'API

```bash
# créer une note
curl -X POST localhost:8080/notes \
  -H "Content-Type: application/json" \
  -d '{"text": "Réviser Docker"}'

# lister les notes
curl localhost:8080/notes

# supprimer la note 1
curl -X DELETE localhost:8080/notes/1

# état de l'API et de la base
curl localhost:8080/health
```

## Tester la persistance

```bash
docker compose down           # supprime conteneurs et réseau
docker compose up -d          # recrée les conteneurs
curl localhost:8080/notes     # les notes sont toujours là (volume pgdata)

docker compose down -v        # supprime aussi le volume : notes perdues
```

## Commandes utiles

| Commande | Rôle |
|---|---|
| `docker compose ps` | état et santé des services |
| `docker compose logs -f web` | logs de l'API |
| `docker compose exec db psql -U notes quicknotes` | shell SQL |
| `docker compose down` | arrêt (le volume reste) |
