# Installation de GitLab Community Edition + GanttLab

Ce guide explique pas à pas l'installation de **GitLab Community Edition
(CE)** ainsi que de **GanttLab** sur un serveur Linux (Ubuntu
20.04/22.04).

Objectif : - Déployer une plateforme de gestion de projet complète -
Utiliser GitLab CE pour : - le versionnement - les issues - les
pipelines CI/CD - Ajouter GanttLab pour la planification Gantt des
projets

------------------------------------------------------------------------

## 🖥️ Pré-requis système

Configuration minimale recommandée :

  Élément    Minimum
  ---------- -------------------
  OS         Ubuntu 20.04+
  RAM        4 Go (8 Go idéal)
  CPU        2 vCPU
  Stockage   20 Go
  Accès      Root / sudo
  Réseau     Accès Internet

------------------------------------------------------------------------

## 🔧 Étape 1 -- Mise à jour du système

``` bash
sudo apt update && sudo apt upgrade -y
sudo apt install -y curl ca-certificates tzdata openssh-server
```

------------------------------------------------------------------------

## 🔐 Étape 2 -- Configuration du pare-feu

``` bash
sudo apt install -y ufw
sudo ufw allow OpenSSH
sudo ufw allow http
sudo ufw allow https
sudo ufw enable
```

------------------------------------------------------------------------

## 📦 Étape 3 -- Installation de GitLab Community Edition

``` bash
curl https://packages.gitlab.com/install/repositories/gitlab/gitlab-ce/script.deb.sh | sudo bash
sudo EXTERNAL_URL="http://IP_DU_SERVEUR" apt install gitlab-ce
sudo gitlab-ctl reconfigure
sudo cat /etc/gitlab/initial_root_password
```

------------------------------------------------------------------------

## 📊 Étape 4 -- Installation de GanttLab

``` bash
sudo apt install -y git nodejs npm
cd /opt
sudo git clone https://github.com/GanttLab/ganttlab.git
cd ganttlab
sudo npm install
```

Créer le fichier `.env` :

``` env
GITLAB_URL=http://IP_DU_SERVEUR
GITLAB_TOKEN=VOTRE_TOKEN_GITLAB
PORT=3000
```

Lancer GanttLab :

``` bash
npm start
```

------------------------------------------------------------------------

## 🚀 Démarrage automatique

``` bash
sudo npm install -g pm2
pm2 start npm --name "ganttlab" -- start
pm2 startup
pm2 save
```

------------------------------------------------------------------------

## 🧩 Architecture finale

    [ Utilisateur ]
          |
          v
    [ GitLab CE ] ---- API ----> [ GanttLab ]
          |
      Projets / Issues / Dépôts

------------------------------------------------------------------------

Ce duo permet une gestion de projet complète, open source et
auto-hébergée.
