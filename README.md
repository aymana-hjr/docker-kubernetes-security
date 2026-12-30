# SecureTask — Docker & Kubernetes Security

Projet académique S5, cycle ingénieur Génie informatique, option Sécurité Cloud et Ingénierie Logicielle (SCIL), ENSA Khouribga.

SecureTask est une application de gestion de tâches utilisée comme laboratoire de sécurité cloud-native. Le projet compare une configuration initiale à une infrastructure durcie en appliquant plusieurs couches de défense.

## Architecture

```mermaid
flowchart TB
    U[Utilisateur] --> F[Frontend Nginx]
    F -->|TCP 5000| B[Backend Python]
    B -->|TCP 3306| D[MySQL]
    D --> P[(PVC)]
    K[Kyverno et Pod Security Admission] -. Contrôle d'admission .-> F
    K -.-> B
    K -.-> D
    A[Falco / Modern eBPF] -. Surveillance runtime .-> B
    A -.-> D
```

Le frontend ne doit pas pouvoir accéder directement à MySQL. Les Network Policies ingress autorisent les flux nécessaires au fonctionnement applicatif.

## Technologies et protections

| Couche | Outil / mécanisme |
|---|---|
| Conteneurisation | Docker, images V1/V2, builds multi-stage |
| Orchestration | Kubernetes, Minikube, Helm |
| Audit des dépendances | Trivy, SBOM CycloneDX |
| Audit de configuration | Kube-bench, CIS Kubernetes Benchmark |
| Identités | RBAC, comptes de service dédiés, token automount désactivé |
| Réseau | Calico, Network Policies |
| Secrets | Références séparées pour l'application et l'administration MySQL |
| Durcissement | Non-root, Seccomp RuntimeDefault, capabilities supprimées |
| Admission | Pod Security Restricted, Kyverno en mode Deny |
| Runtime | Falco et règles personnalisées |

## Résultats finaux (30 décembre 2026)

| Indicateur | V1 / avant | V2 / après |
|---|---:|---:|
| Occurrences Trivy | 6 731 | 489 |
| Critical + High | 819 | 144 |
| Critical | 9 | 3 |
| CIS PASS / FAIL / WARN | 48 / 22 / 61 | 48 / 22 / 61 |

Réduction globale des occurrences : **92,74 %**. Les six images sont exportées de Minikube et analysées avec Trivy 0.77.0 et la même base de vulnérabilités. Les résultats historiques sont présentés séparément ci-dessous. Après reprise du cluster, 9/9 refus RBAC, 3/3 flux conformes, 18/18 contrôles Kyverno et 4/4 actions Falco sont observés. Neuf tâches historiques sont retrouvées ; une dixième tâche est créée puis relue.

## Résultats historiques (23 décembre 2026)

| Indicateur | Avant | Après |
|---|---:|---:|
| Occurrences de vulnérabilités des images | 6 316 | 454 |
| Critical + High | 753 | 144 |
| Taille cumulée des images (Mo) | 766,12 | 328,83 |
| Composants SBOM | 776 | 314 |
| Contrôles Kyverno conformes | 12/18 | 18/18 |

La réduction historique des occurrences de vulnérabilités est de **92,81 %**. Les images ont été comparées avec la même base de vulnérabilités. Quatre scénarios Falco ont généré les alertes attendues ; quatre tests d'admission Kyverno ont produit les décisions attendues. Ces mesures sont limitées au laboratoire et aux contrôles testés.

## Organisation

```text
application/              Sources frontend, backend et base de données
docker/
  vulnerable/             Images de référence
  hardened/               Images durcies
kubernetes/
  vulnerable/             Manifests initiaux
  hardened/               Manifests durcis
security/                 RBAC, réseau, secrets, PSS, CIS, Falco, Kyverno
tests/                    Scénarios de validation (à lancer en simulation si indiqué)
documentation/            Documentation et rapport nettoyé
audit/                    Rapports assainis, si publiables
```

## Laboratoire

Environnement de référence : Windows PowerShell, Docker Desktop, Minikube, profil et contexte `security-lab`, namespace `securetask`.

Exemple de vérification sur un cluster déjà préparé :

```powershell
minikube status -p security-lab
kubectl --context security-lab -n securetask get pods
kubectl --context security-lab -n securetask get policyreports
```

Accès à l'application (terminal séparé) :

```powershell
kubectl --context security-lab -n securetask port-forward service/frontend 18086:80
```

L'interface est accessible à `http://127.0.0.1:18086`. Vérification de l'API :

```powershell
Invoke-RestMethod http://127.0.0.1:18086/api/health
```

Les manifests de référence vulnérables ne doivent pas être déployés en production. Les tests Kyverno non conformes sont destinés au dry-run serveur.

## État du projet

- [x] Audit initial et durcissement des images
- [x] RBAC, réseau, secrets et Pod Security Standards
- [x] Surveillance runtime avec Falco
- [x] Policy as Code avec Kyverno
- [x] Audit final comparatif (phase 13) exécuté et documenté
- [ ] Confirmer l’export Falco final et la cohérence des manifests JSON durcis
- [ ] Finalisation de la documentation et vérification de reproductibilité (phase 14)

## Sécurité et limites

Les secrets réels, kubeconfigs, tokens, sauvegardes SQL et preuves sensibles ne sont pas publiés. Les limites connues comprennent 3 occurrences critiques et 141 HIGH restantes, l'absence de preuve de restauration de sauvegarde, les contrôles CIS encore à évaluer et le contexte Minikube à nœud unique.

## Auteur


Projet pédagogique, à utiliser uniquement dans un environnement autorisé.
