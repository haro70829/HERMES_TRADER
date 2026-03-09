#!/usr/bin/env python3
# -*- coding: utf-8 -*-

"""
HERMES CRYPTO TRADER - ÉDITION ULTRA INTERACTIVE
Le must-have du trader ninja 🥷
"""

import tkinter as tk
from tkinter import ttk, messagebox, font
import requests
import json
import threading
import time
from datetime import datetime
import random
import math
import os

# Essayer d'importer les modules optionnels
try:
    import matplotlib.pyplot as plt
    from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg
    MATPLOTLIB_OK = True
except ImportError:
    MATPLOTLIB_OK = False
    print("ℹ️  matplotlib pas installé. Les graphiques seront en ASCII.")

try:
    import pygame
    pygame.mixer.init()
    SONS_OK = True
except ImportError:
    SONS_OK = False
    print("ℹ️  pygame pas installé. Pas de sons.")

# ==================================================
# CONFIGURATION
# ==================================================

CRYPTOS = [
    "bitcoin", "ethereum", "binancecoin", "solana", "ripple",
    "dogecoin", "cardano", "polkadot", "litecoin", "chainlink",
    "avalanche-2", "polygon", "tron", "stellar", "uniswap"
]

NOMS = {
    "bitcoin": "BTC", "ethereum": "ETH", "binancecoin": "BNB",
    "solana": "SOL", "ripple": "XRP", "dogecoin": "DOGE",
    "cardano": "ADA", "polkadot": "DOT", "litecoin": "LTC",
    "chainlink": "LINK", "avalanche-2": "AVAX", "polygon": "MATIC",
    "tron": "TRX", "stellar": "XLM", "uniswap": "UNI"
}

COULEURS = {
    "bg_dark": "#0D1117",
    "bg_medium": "#161B22",
    "bg_light": "#21262D",
    "text": "#C9D1D9",
    "text_bright": "#FFFFFF",
    "green": "#00FF9D",
    "green_dark": "#007B5E",
    "red": "#FF5555",
    "red_dark": "#AA2222",
    "blue": "#58A6FF",
    "yellow": "#FFD966",
    "purple": "#BC8CFF"
}

# ==================================================
# APPLICATION PRINCIPALE
# ==================================================

class HermesUltraGUI:
    def __init__(self, root):
        self.root = root
        self.root.title("🥷 HERMES CRYPTO TRADER - ÉDITION ULTIME")
        self.root.geometry("1200x800")
        
        # Configuration du thème sombre
        self.root.configure(bg=COULEURS["bg_dark"])
        
        # Variables
        self.prix_data = {}
        self.prix_precedents = {}
        self.portefeuille = self.charger_portefeuille()
        self.alertes = []
        self.mode_nuit = self.est_nuit()
        self.graphique_visible = False
        self.compte_rebond = 60
        self.historique_prix = {crypto: [] for crypto in CRYPTOS}
        
        # Configuration des polices
        self.font_titre = font.Font(family="Helvetica", size=24, weight="bold")
        self.font_normal = font.Font(family="Helvetica", size=10)
        self.font_gros = font.Font(family="Helvetica", size=14, weight="bold")
        
        # Création de l'interface
        self.creer_interface()
        
        # Lancement des mises à jour
        self.mettre_a_jour_prix()
        self.animer_compteur()
    
    def est_nuit(self):
        """Détermine si on est en mode nuit"""
        heure = datetime.now().hour
        return heure < 6 or heure > 19
    
    def creer_interface(self):
        """Crée l'interface ultra complète"""
        
        # ==========================================
        # BARRE DE TITRE ANIMÉE
        # ==========================================
        self.titre_frame = tk.Frame(self.root, bg=COULEURS["bg_medium"], height=60)
        self.titre_frame.pack(fill=tk.X)
        
        self.titre_label = tk.Label(
            self.titre_frame,
            text="🥷  HERMES CRYPTO TRADER  🥷",
            font=self.font_titre,
            bg=COULEURS["bg_medium"],
            fg=COULEURS["green"]
        )
        self.titre_label.pack(pady=10)
        
        # Animation du titre (clignotement doux)
        self.animer_titre()
        
        # ==========================================
        # PANEL PRINCIPAL (2 colonnes)
        # ==========================================
        self.panel_principal = tk.Frame(self.root, bg=COULEURS["bg_dark"])
        self.panel_principal.pack(fill=tk.BOTH, expand=True, padx=10, pady=10)
        
        # Colonne gauche (prix + graphiques)
        self.colonne_gauche = tk.Frame(self.panel_principal, bg=COULEURS["bg_dark"])
        self.colonne_gauche.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        
        # Colonne droite (portefeuille + actions)
        self.colonne_droite = tk.Frame(self.panel_principal, bg=COULEURS["bg_dark"], width=350)
        self.colonne_droite.pack(side=tk.RIGHT, fill=tk.Y, padx=(10, 0))
        self.colonne_droite.pack_propagate(False)
        
        # ==========================================
        # TABLEAU DES PRIX (COLONNE GAUCHE)
        # ==========================================
        self.prix_frame = tk.LabelFrame(
            self.colonne_gauche,
            text="📊  MARCHÉ EN DIRECT",
            font=self.font_gros,
            bg=COULEURS["bg_medium"],
            fg=COULEURS["text_bright"],
            padx=10,
            pady=10
        )
        self.prix_frame.pack(fill=tk.BOTH, expand=True)
        
        # Canvas avec scrollbar pour les prix
        self.canvas_prix = tk.Canvas(
            self.prix_frame,
            bg=COULEURS["bg_medium"],
            highlightthickness=0
        )
        self.scrollbar_prix = tk.Scrollbar(
            self.prix_frame,
            orient="vertical",
            command=self.canvas_prix.yview
        )
        self.frame_cryptos = tk.Frame(self.canvas_prix, bg=COULEURS["bg_medium"])
        
        self.frame_cryptos.bind(
            "<Configure>",
            lambda e: self.canvas_prix.configure(scrollregion=self.canvas_prix.bbox("all"))
        )
        
        self.canvas_prix.create_window((0, 0), window=self.frame_cryptos, anchor="nw")
        self.canvas_prix.configure(yscrollcommand=self.scrollbar_prix.set)
        
        self.canvas_prix.pack(side="left", fill="both", expand=True)
        self.scrollbar_prix.pack(side="right", fill="y")
        
        # En-têtes du tableau
        self.creer_en_tetes_prix()
        
        # Labels pour chaque crypto
        self.labels_prix = {}
        self.barres_progression = {}
        self.creer_lignes_prix()
        
        # ==========================================
        # GRAPHIQUES
        # ==========================================
        self.graph_frame = tk.LabelFrame(
            self.colonne_gauche,
            text="📈  GRAPHIQUE",
            font=self.font_gros,
            bg=COULEURS["bg_medium"],
            fg=COULEURS["text_bright"],
            padx=10,
            pady=10
        )
        self.graph_frame.pack(fill=tk.X, pady=(10, 0))
        
        self.graph_crypto_var = tk.StringVar(value="bitcoin")
        self.graph_menu = ttk.Combobox(
            self.graph_frame,
            textvariable=self.graph_crypto_var,
            values=[f"{NOMS.get(c, c)}" for c in CRYPTOS],
            state="readonly"
        )
        self.graph_menu.pack(pady=5)
        self.graph_menu.bind('<<ComboboxSelected>>', lambda e: self.afficher_graphique())
        
        self.graph_canvas = tk.Frame(self.graph_frame, bg=COULEURS["bg_medium"], height=150)
        self.graph_canvas.pack(fill=tk.X, pady=5)
        
        # ==========================================
        # PORTEFEUILLE (COLONNE DROITE)
        # ==========================================
        self.portefeuille_frame = tk.LabelFrame(
            self.colonne_droite,
            text="💰  PORTEFEUILLE",
            font=self.font_gros,
            bg=COULEURS["bg_medium"],
            fg=COULEURS["text_bright"],
            padx=10,
            pady=10
        )
        self.portefeuille_frame.pack(fill=tk.X, pady=(0, 10))
        
        # Cash
        self.cash_frame = tk.Frame(self.portefeuille_frame, bg=COULEURS["bg_medium"])
        self.cash_frame.pack(fill=tk.X, pady=5)
        
        tk.Label(
            self.cash_frame,
            text="💵 CASH:",
            font=self.font_normal,
            bg=COULEURS["bg_medium"],
            fg=COULEURS["text"]
        ).pack(side=tk.LEFT)
        
        self.cash_label = tk.Label(
            self.cash_frame,
            text="$1,000.00",
            font=self.font_gros,
            bg=COULEURS["bg_medium"],
            fg=COULEURS["green"]
        )
        self.cash_label.pack(side=tk.RIGHT)
        
        # Séparateur
        ttk.Separator(self.portefeuille_frame, orient='horizontal').pack(fill=tk.X, pady=5)
        
        # Cryptos possédées
        self.cryptos_frame = tk.Frame(self.portefeuille_frame, bg=COULEURS["bg_medium"])
        self.cryptos_frame.pack(fill=tk.X)
        
        self.portefeuille_labels = {}
        self.creer_portefeuille_labels()
        
        # Séparateur
        ttk.Separator(self.portefeuille_frame, orient='horizontal').pack(fill=tk.X, pady=5)
        
        # Total
        self.total_frame = tk.Frame(self.portefeuille_frame, bg=COULEURS["bg_medium"])
        self.total_frame.pack(fill=tk.X, pady=5)
        
        tk.Label(
            self.total_frame,
            text="💰 TOTAL:",
            font=self.font_gros,
            bg=COULEURS["bg_medium"],
            fg=COULEURS["text_bright"]
        ).pack(side=tk.LEFT)
        
        self.total_label = tk.Label(
            self.total_frame,
            text="$1,000.00",
            font=self.font_gros,
            bg=COULEURS["bg_medium"],
            fg=COULEURS["yellow"]
        )
        self.total_label.pack(side=tk.RIGHT)
        
        # ==========================================
        # ALERTES
        # ==========================================
        self.alertes_frame = tk.LabelFrame(
            self.colonne_droite,
            text="🔔  ALERTES",
            font=self.font_gros,
            bg=COULEURS["bg_medium"],
            fg=COULEURS["text_bright"],
            padx=10,
            pady=10
        )
        self.alertes_frame.pack(fill=tk.X, pady=(0, 10))
        
        self.alertes_listbox = tk.Listbox(
            self.alertes_frame,
            bg=COULEURS["bg_light"],
            fg=COULEURS["text"],
            height=5,
            highlightthickness=0
        )
        self.alertes_listbox.pack(fill=tk.X)
        
        # ==========================================
        # BOUTONS D'ACTION
        # ==========================================
        self.actions_frame = tk.Frame(self.colonne_droite, bg=COULEURS["bg_dark"])
        self.actions_frame.pack(fill=tk.X)
        
        # Boutons avec effets de survol
        self.creer_bouton_style("💰 ACHETER", self.ouvrir_achat, COULEURS["green"], COULEURS["green_dark"]).pack(fill=tk.X, pady=2)
        self.creer_bouton_style("💸 VENDRE", self.ouvrir_vente, COULEURS["red"], COULEURS["red_dark"]).pack(fill=tk.X, pady=2)
        self.creer_bouton_style("🔄 RAFRAÎCHIR", self.mettre_a_jour_prix, COULEURS["blue"], "#1F4A7A").pack(fill=tk.X, pady=2)
        self.creer_bouton_style("📊 GRAPHIQUE", self.toggle_graphique, COULEURS["purple"], "#6A4A9A").pack(fill=tk.X, pady=2)
        self.creer_bouton_style("⚙️ ALERTE +", self.ajouter_alerte, COULEURS["yellow"], "#AA8A2A").pack(fill=tk.X, pady=2)
        
        # ==========================================
        # BARRE DE STATUT
        # ==========================================
        self.status_frame = tk.Frame(self.root, bg=COULEURS["bg_medium"], height=30)
        self.status_frame.pack(fill=tk.X, side=tk.BOTTOM)
        
        self.status_label = tk.Label(
            self.status_frame,
            text="🚀 Prêt à trader...",
            bg=COULEURS["bg_medium"],
            fg=COULEURS["text"],
            anchor=tk.W
        )
        self.status_label.pack(side=tk.LEFT, padx=10)
        
        self.compteur_label = tk.Label(
            self.status_frame,
            text="⏱️ Prochain rafraîchissement: 60s",
            bg=COULEURS["bg_medium"],
            fg=COULEURS["text"],
            anchor=tk.E
        )
        self.compteur_label.pack(side=tk.RIGHT, padx=10)
    
    def creer_en_tetes_prix(self):
        """Crée les en-têtes du tableau des prix"""
        en_tete_frame = tk.Frame(self.frame_cryptos, bg=COULEURS["bg_light"])
        en_tete_frame.pack(fill=tk.X, pady=(0, 5))
        
        colonnes = ["Crypto", "Prix (USD)", "24h", "Variation", "Volume"]
        largeurs = [8, 15, 10, 15, 10]
        
        for i, (col, larg) in enumerate(zip(colonnes, largeurs)):
            label = tk.Label(
                en_tete_frame,
                text=col,
                width=larg,
                bg=COULEURS["bg_light"],
                fg=COULEURS["text_bright"],
                font=self.font_normal
            )
            label.grid(row=0, column=i, padx=2, pady=2)
    
    def creer_lignes_prix(self):
        """Crée les lignes pour chaque crypto"""
        for i, crypto in enumerate(CRYPTOS):
            ligne_frame = tk.Frame(self.frame_cryptos, bg=COULEURS["bg_medium"])
            ligne_frame.pack(fill=tk.X, pady=1)
            
            # Couleur de fond alternée
            if i % 2 == 0:
                ligne_frame.configure(bg=COULEURS["bg_medium"])
            else:
                ligne_frame.configure(bg=COULEURS["bg_light"])
            
            # Nom
            nom_label = tk.Label(
                ligne_frame,
                text=f"{NOMS.get(crypto, crypto)}",
                width=8,
                anchor="w",
                bg=ligne_frame['bg'],
                fg=COULEURS["text_bright"],
                font=self.font_normal
            )
            nom_label.grid(row=0, column=0, padx=2, sticky="w")
            
            # Prix
            prix_label = tk.Label(
                ligne_frame,
                text="---",
                width=15,
                anchor="e",
                bg=ligne_frame['bg'],
                fg=COULEURS["text"],
                font=self.font_normal
            )
            prix_label.grid(row=0, column=1, padx=2)
            
            # Variation 24h
            change_label = tk.Label(
                ligne_frame,
                text="---",
                width=10,
                anchor="e",
                bg=ligne_frame['bg'],
                fg=COULEURS["text"],
                font=self.font_normal
            )
            change_label.grid(row=0, column=2, padx=2)
            
            # Barre de progression
            barre_frame = tk.Frame(ligne_frame, width=100, height=15, bg=COULEURS["bg_light"])
            barre_frame.grid(row=0, column=3, padx=2)
            barre_frame.grid_propagate(False)
            
            barre = tk.Frame(barre_frame, bg=COULEURS["green"], width=0, height=15)
            barre.place(x=0, y=0)
            
            # Pourcentage dans la barre
            pct_label = tk.Label(
                barre_frame,
                text="0%",
                bg=barre_frame['bg'],
                fg=COULEURS["text_bright"],
                font=("Helvetica", 8)
            )
            pct_label.place(relx=0.5, rely=0.5, anchor="center")
            
            self.labels_prix[crypto] = (prix_label, change_label, pct_label, barre)
    
    def creer_portefeuille_labels(self):
        """Crée les labels pour le portefeuille"""
        for crypto in ["bitcoin", "dogecoin", "ethereum"]:
            ligne_frame = tk.Frame(self.cryptos_frame, bg=COULEURS["bg_medium"])
            ligne_frame.pack(fill=tk.X, pady=2)
            
            tk.Label(
                ligne_frame,
                text=f"{NOMS.get(crypto, crypto)}:",
                width=6,
                anchor="w",
                bg=COULEURS["bg_medium"],
                fg=COULEURS["text"]
            ).pack(side=tk.LEFT)
            
            quantite_label = tk.Label(
                ligne_frame,
                text="0.00",
                bg=COULEURS["bg_medium"],
                fg=COULEURS["text"]
            )
            quantite_label.pack(side=tk.LEFT, padx=(5, 0))
            
            valeur_label = tk.Label(
                ligne_frame,
                text="($0.00)",
                bg=COULEURS["bg_medium"],
                fg=COULEURS["text"]
            )
            valeur_label.pack(side=tk.RIGHT)
            
            self.portefeuille_labels[crypto] = (quantite_label, valeur_label)
    
    def creer_bouton_style(self, texte, commande, couleur, couleur_sombre):
        """Crée un bouton avec effet de survol"""
        bouton = tk.Button(
            self.actions_frame,
            text=texte,
            bg=couleur,
            fg="white",
            font=self.font_gros,
            bd=0,
            padx=20,
            pady=10,
            cursor="hand2",
            command=commande
        )
        
        def on_enter(e):
            bouton['bg'] = couleur_sombre
        
        def on_leave(e):
            bouton['bg'] = couleur
        
        bouton.bind("<Enter>", on_enter)
        bouton.bind("<Leave>", on_leave)
        
        return bouton
    
    def animer_titre(self):
        """Animation du titre (effet de glow)"""
        couleurs = [COULEURS["green"], COULEURS["blue"], COULEURS["purple"], COULEURS["green"]]
        
        def change_couleur(i=0):
            self.titre_label.config(fg=couleurs[i % len(couleurs)])
            self.root.after(500, change_couleur, i+1)
        
        change_couleur()
    
    def animer_compteur(self):
        """Animation du compteur de rafraîchissement"""
        if self.compte_rebond > 0:
            self.compte_rebond -= 1
            self.compteur_label.config(text=f"⏱️ Prochain rafraîchissement: {self.compte_rebond}s")
        
        self.root.after(1000, self.animer_compteur)
    
    def mettre_a_jour_prix(self):
        """Récupère les prix et met à jour l'affichage"""
        self.status_label.config(text="📡 Mise à jour des prix...")
        self.compte_rebond = 60
        
        def fetch():
            try:
                url = "https://api.coingecko.com/api/v3/simple/price"
                params = {
                    "ids": ",".join(CRYPTOS),
                    "vs_currencies": "usd",
                    "include_24hr_change": "true",
                    "include_24hr_vol": "true"
                }
                
                response = requests.get(url, params=params, timeout=10)
                data = response.json()
                
                # Sauvegarde des prix précédents
                self.prix_precedents = self.prix_data.copy()
                
                # Mise à jour
                self.root.after(0, self.afficher_prix, data)
                
                # Vérification des alertes
                self.root.after(0, self.verifier_alertes, data)
                
            except Exception as e:
                self.root.after(0, self.status_label.config, 
                              text=f"❌ Erreur: {str(e)}")
        
        thread = threading.Thread(target=fetch)
        thread.daemon = True
        thread.start()
        
        self.root.after(60000, self.mettre_a_jour_prix)
    
    def afficher_prix(self, data):
        """Affiche les prix avec animations"""
        self.prix_data = data
        
        for crypto in CRYPTOS:
            if crypto in data:
                prix = data[crypto]['usd']
                change = data[crypto]['usd_24h_change']
                volume = data[crypto].get('usd_24h_vol', 0)
                
                prix_label, change_label, pct_label, barre = self.labels_prix[crypto]
                
                # Animation du prix
                prix_avant = self.prix_precedents.get(crypto, {}).get('usd', prix)
                
                if prix > prix_avant:
                    couleur_flash = COULEURS["green"]
                    self.flash_label(prix_label, couleur_flash)
                elif prix < prix_avant:
                    couleur_flash = COULEURS["red"]
                    self.flash_label(prix_label, couleur_flash)
                
                # Formatage du prix
                if prix < 1:
                    prix_text = f"${prix:.4f}"
                elif prix < 100:
                    prix_text = f"${prix:.2f}"
                else:
                    prix_text = f"${prix:,.0f}"
                
                prix_label.config(text=prix_text)
                
                # Variation
                if change > 0:
                    change_label.config(text=f"▲ {change:.2f}%", fg=COULEURS["green"])
                elif change < 0:
                    change_label.config(text=f"▼ {change:.2f}%", fg=COULEURS["red"])
                else:
                    change_label.config(text=f"• {change:.2f}%", fg=COULEURS["text"])
                
                # Barre de progression (simulée avec le volume relatif)
                volume_relatif = min(abs(change) * 10, 100)  # Simplifié
                barre.config(width=int(volume_relatif))
                pct_label.config(text=f"{change:.1f}%")
                
                # Historique pour les graphiques
                self.historique_prix[crypto].append(prix)
                if len(self.historique_prix[crypto]) > 20:
                    self.historique_prix[crypto].pop(0)
        
        self.status_label.config(text=f"✅ Mis à jour: {datetime.now().strftime('%H:%M:%S')}")
        
        # Mise à jour du portefeuille
        self.mettre_a_jour_portefeuille()
        
        # Mise à jour du graphique si visible
        if self.graphique_visible:
            self.afficher_graphique()
    
    def flash_label(self, label, couleur):
        """Fait clignoter un label"""
        def flash():
            current_fg = label.cget("fg")
            label.config(fg=couleur)
            self.root.after(300, lambda: label.config(fg=current_fg))
        
        self.root.after(0, flash)
    
    def mettre_a_jour_portefeuille(self):
        """Met à jour l'affichage du portefeuille"""
        # Cash
        cash = self.portefeuille.get('usd', 1000)
        self.cash_label.config(text=f"${cash:,.2f}")
        
        # Cryptos
        total = cash
        cryptos = self.portefeuille.get('cryptos', {})
        
        for crypto, (quantite_label, valeur_label) in self.portefeuille_labels.items():
            if crypto in cryptos and crypto in self.prix_data:
                quantite = cryptos[crypto]
                prix = self.prix_data[crypto]['usd']
                valeur = quantite * prix
                total += valeur
                
                quantite_label.config(text=f"{quantite:.6f}")
                valeur_label.config(text=f"(${valeur:,.2f})")
            else:
                quantite_label.config(text="0.00")
                valeur_label.config(text="($0.00)")
        
        # Total avec animation
        ancien_total = float(self.total_label.cget("text").replace("$", "").replace(",", ""))
        if total > ancien_total:
            self.total_label.config(text=f"${total:,.2f}", fg=COULEURS["green"])
            self.afficher_notification("🎉 PORTEFEUILLE EN HAUSSE !", "green")
        elif total < ancien_total:
            self.total_label.config(text=f"${total:,.2f}", fg=COULEURS["red"])
        else:
            self.total_label.config(text=f"${total:,.2f}", fg=COULEURS["yellow"])
    
    def afficher_notification(self, message, couleur):
        """Affiche une notification temporaire"""
        notif = tk.Toplevel(self.root)
        notif.overrideredirect(True)
        notif.configure(bg=couleur)
        
        label = tk.Label(
            notif,
            text=message,
            bg=couleur,
            fg="white",
            font=self.font_gros,
            padx=20,
            pady=10
        )
        label.pack()
        
        # Position en haut à droite
        x = self.root.winfo_x() + self.root.winfo_width() - 300
        y = self.root.winfo_y() + 50
        notif.geometry(f"+{x}+{y}")
        
        # Disparition après 3 secondes
        self.root.after(3000, notif.destroy)
    
    def verifier_alertes(self, data):
        """Vérifie les alertes"""
        for alerte in self.alertes:
            crypto = alerte['crypto']
            seuil = alerte['seuil']
            
            if crypto in data and data[crypto]['usd'] >= seuil:
                message = f"🚨 {NOMS.get(crypto)} a atteint ${seuil:,.4f} !"
                self.alertes_listbox.insert(0, message)
                self.alertes_listbox.itemconfig(0, fg=COULEURS["yellow"])
                
                # Son si disponible
                if SONS_OK:
                    self.jouer_son()
                
                # Notification
                self.afficher_notification(message, COULEURS["yellow"])
    
    def jouer_son(self):
        """Joue un son de notification"""
        try:
            # Bip système
            print('\a')
        except:
            pass
    
    def toggle_graphique(self):
        """Affiche ou cache le graphique"""
        self.graphique_visible = not self.graphique_visible
        if self.graphique_visible:
            self.afficher_graphique()
    
    def afficher_graphique(self):
        """Affiche un graphique ASCII ou matplotlib"""
        crypto = self.graph_crypto_var.get()
        crypto_id = None
        
        for c in CRYPTOS:
            if NOMS.get(c, c) == crypto:
                crypto_id = c
                break
        
        if not crypto_id or crypto_id not in self.historique_prix:
            return
        
        historique = self.historique_prix[crypto_id]
        if len(historique) < 2:
            return
        
        if MATPLOTLIB_OK and self.graphique_visible:
            self.afficher_graphique_matplotlib(crypto_id, historique)
        else:
            self.afficher_graphique_ascii(crypto_id, historique)
    
    def afficher_graphique_matplotlib(self, crypto_id, historique):
        """Affiche un graphique avec matplotlib"""
        # Nettoyer l'ancien graphique
        for widget in self.graph_canvas.winfo_children():
            widget.destroy()
        
        fig, ax = plt.subplots(figsize=(6, 2), dpi=80)
        fig.patch.set_facecolor(COULEURS["bg_medium"])
        ax.set_facecolor(COULEURS["bg_light"])
        
        ax.plot(historique, color=COULEURS["green"], linewidth=2)
        ax.fill_between(range(len(historique)), historique, alpha=0.3, color=COULEURS["green"])
        
        ax.spines['bottom'].set_color(COULEURS["text"])
        ax.spines['top'].set_color(COULEURS["text"])
        ax.spines['left'].set_color(COULEURS["text"])
        ax.spines['right'].set_color(COULEURS["text"])
        
        ax.tick_params(colors=COULEURS["text"])
        ax.set_title(f"{NOMS.get(crypto_id)} - Dernières valeurs", color=COULEURS["text_bright"])
        
        canvas = FigureCanvasTkAgg(fig, master=self.graph_canvas)
        canvas.draw()
        canvas.get_tk_widget().pack(fill=tk.BOTH, expand=True)
    
    def afficher_graphique_ascii(self, crypto_id, historique):
        """Affiche un graphique en ASCII"""
        for widget in self.graph_canvas.winfo_children():
            widget.destroy()
        
        if not historique:
            return
        
        # Normalisation
        min_val = min(historique)
        max_val = max(historique)
        plage = max_val - min_val if max_val > min_val else 1
        
        hauteur = 5
        largeur = min(len(historique), 50)
        
        # Création du graphique
        points = [int((v - min_val) / plage * (hauteur - 1)) for v in historique[-largeur:]]
        
        graphique = ""
        for y in range(hauteur - 1, -1, -1):
            ligne = ""
            for x in range(len(points)):
                if points[x] >= y:
                    ligne += "█"
                else:
                    ligne += " "
            graphique += ligne + "\n"
        
        # Affichage
        label = tk.Label(
            self.graph_canvas,
            text=graphique,
            font=("Courier", 10),
            bg=COULEURS["bg_medium"],
            fg=COULEURS["green"],
            justify=tk.LEFT
        )
        label.pack()
    
    def ajouter_alerte(self):
        """Ouvre la fenêtre d'ajout d'alerte"""
        fenetre = tk.Toplevel(self.root)
        fenetre.title("Ajouter une alerte")
        fenetre.geometry("300x200")
        fenetre.configure(bg=COULEURS["bg_medium"])
        
        tk.Label(
            fenetre,
            text="Crypto:",
            bg=COULEURS["bg_medium"],
            fg=COULEURS["text"]
        ).pack(pady=5)
        
        crypto_var = tk.StringVar()
        combo = ttk.Combobox(fenetre, textvariable=crypto_var)
        combo['values'] = [f"{NOMS.get(c, c)}" for c in CRYPTOS]
        combo.pack(pady=5)
        
        tk.Label(
            fenetre,
            text="Prix seuil ($):",
            bg=COULEURS["bg_medium"],
            fg=COULEURS["text"]
        ).pack(pady=5)
        
        seuil_entry = tk.Entry(fenetre)
        seuil_entry.pack(pady=5)
        
        def ajouter():
            try:
                crypto_choisie = None
                for c in CRYPTOS:
                    if NOMS.get(c, c) == crypto_var.get():
                        crypto_choisie = c
                        break
                
                seuil = float(seuil_entry.get())
                
                self.alertes.append({
                    "crypto": crypto_choisie,
                    "seuil": seuil
                })
                
                self.alertes_listbox.insert(0, f"🔔 Alerte {NOMS.get(crypto_choisie)} à ${seuil:,.4f}")
                fenetre.destroy()
            except:
                messagebox.showerror("Erreur", "Valeurs invalides")
        
        tk.Button(
            fenetre,
            text="AJOUTER",
            bg=COULEURS["green"],
            fg="white",
            command=ajouter
        ).pack(pady=10)
    
    def ouvrir_achat(self):
        """Ouvre la fenêtre d'achat"""
        if not self.prix_data:
            messagebox.showerror("Erreur", "Attends que les prix soient chargés !")
            return
        
        fenetre = tk.Toplevel(self.root)
        fenetre.title("💰 ACHAT")
        fenetre.geometry("400x400")
        fenetre.configure(bg=COULEURS["bg_medium"])
        
        tk.Label(
            fenetre,
            text="Choisis ta crypto:",
            font=self.font_gros,
            bg=COULEURS["bg_medium"],
            fg=COULEURS["text_bright"]
        ).pack(pady=10)
        
        crypto_var = tk.StringVar()
        combo = ttk.Combobox(fenetre, textvariable=crypto_var)
        combo['values'] = [f"{NOMS.get(c, c)} - ${self.prix_data[c]['usd']:,.4f}" for c in CRYPTOS if c in self.prix_data]
        combo.pack(pady=5)
        
        tk.Label(
            fenetre,
            text="Montant à investir ($):",
            bg=COULEURS["bg_medium"],
            fg=COULEURS["text"]
        ).pack(pady=10)
        
        montant_var = tk.StringVar()
        montant_entry = tk.Entry(fenetre, textvariable=montant_var)
        montant_entry.pack(pady=5)
        
        # Affichage de la quantité estimée
        quantite_label = tk.Label(
            fenetre,
            text="",
            bg=COULEURS["bg_medium"],
            fg=COULEURS["green"]
        )
        quantite_label.pack(pady=5)
        
        def calculer_quantite(*args):
            try:
                choix = combo.get()
                montant = float(montant_var.get() or 0)
                
                for c in CRYPTOS:
                    if c in self.prix_data and NOMS.get(c, c) in choix:
                        prix = self.prix_data[c]['usd']
                        quantite = montant / prix
                        quantite_label.config(text=f"≈ {quantite:.6f} {NOMS.get(c)}")
                        break
            except:
                quantite_label.config(text="")
        
        montant_var.trace('w', calculer_quantite)
        combo.bind('<<ComboboxSelected>>', calculer_quantite)
        
        def effectuer_achat():
            try:
                choix = combo.get()
                montant = float(montant_var.get())
                
                for c in CRYPTOS:
                    if c in self.prix_data and NOMS.get(c, c) in choix:
                        crypto = c
                        prix = self.prix_data[c]['usd']
                        quantite = montant / prix
                        
                        if montant <= self.portefeuille['usd']:
                            self.portefeuille['usd'] -= montant
                            
                            if crypto in self.portefeuille['cryptos']:
                                self.portefeuille['cryptos'][crypto] += quantite
                            else:
                                self.portefeuille['cryptos'][crypto] = quantite
                            
                            self.sauvegarder_portefeuille()
                            self.mettre_a_jour_portefeuille()
                            
                            messagebox.showinfo(
                                "Succès",
                                f"Achat de {quantite:.6f} {NOMS.get(crypto)} effectué !\nPrix: ${prix:,.4f}"
                            )
                            fenetre.destroy()
                        else:
                            messagebox.showerror("Erreur", "Pas assez de cash !")
                        break
            except:
                messagebox.showerror("Erreur", "Montant invalide")
        
        tk.Button(
            fenetre,
            text="✅ CONFIRMER ACHAT",
            bg=COULEURS["green"],
            fg="white",
            font=self.font_gros,
            command=effectuer_achat
        ).pack(pady=20)
    
    def ouvrir_vente(self):
        """Ouvre la fenêtre de vente"""
        if not self.prix_data:
            messagebox.showerror("Erreur", "Attends que les prix soient chargés !")
            return
        
        fenetre = tk.Toplevel(self.root)
        fenetre.title("💸 VENTE")
        fenetre.geometry("400x400")
        fenetre.configure(bg=COULEURS["bg_medium"])
        
        tk.Label(
            fenetre,
            text="Choisis ta crypto:",
            font=self.font_gros,
            bg=COULEURS["bg_medium"],
            fg=COULEURS["text_bright"]
        ).pack(pady=10)
        
        crypto_var = tk.StringVar()
        combo = ttk.Combobox(fenetre, textvariable=crypto_var)
        
        # Liste des cryptos possédées
        cryptos_possedees = []
        for crypto, quantite in self.portefeuille.get('cryptos', {}).items():
            if crypto in self.prix_data and quantite > 0:
                prix = self.prix_data[crypto]['usd']
                valeur = quantite * prix
                cryptos_possedees.append(f"{NOMS.get(crypto, crypto)} - {quantite:.6f} (${valeur:,.2f})")
        
        combo['values'] = cryptos_possedees
        combo.pack(pady=5)
        
        tk.Label(
            fenetre,
            text="Quantité à vendre (0 = tout):",
            bg=COULEURS["bg_medium"],
            fg=COULEURS["text"]
        ).pack(pady=10)
        
        quantite_var = tk.StringVar()
        quantite_entry = tk.Entry(fenetre, textvariable=quantite_var)
        quantite_entry.pack(pady=5)
        
        # Affichage de la valeur estimée
        valeur_label = tk.Label(
            fenetre,
            text="",
            bg=COULEURS["bg_medium"],
            fg=COULEURS["green"]
        )
        valeur_label.pack(pady=5)
        
        def calculer_valeur(*args):
            try:
                choix = combo.get()
                quantite_input = quantite_var.get()
                
                for crypto, quantite in self.portefeuille.get('cryptos', {}).items():
                    if crypto in self.prix_data and NOMS.get(crypto, crypto) in choix:
                        prix = self.prix_data[crypto]['usd']
                        
                        if quantite_input.strip() == "0" or quantite_input == "":
                            q = quantite
                        else:
                            q = float(quantite_input)
                        
                        valeur = q * prix
                        valeur_label.config(text=f"≈ ${valeur:,.2f}")
                        break
            except:
                valeur_label.config(text="")
        
        quantite_var.trace('w', calculer_valeur)
        combo.bind('<<ComboboxSelected>>', calculer_valeur)
        
        def effectuer_vente():
            try:
                choix = combo.get()
                quantite_input = quantite_var.get()
                
                for crypto, quantite in self.portefeuille.get('cryptos', {}).items():
                    if crypto in self.prix_data and NOMS.get(crypto, crypto) in choix:
                        
                        if quantite_input.strip() == "0" or quantite_input == "":
                            q = quantite
                        else:
                            q = float(quantite_input)
                        
                        if q <= 0 or q > quantite:
                            messagebox.showerror("Erreur", "Quantité invalide")
                            return
                        
                        prix = self.prix_data[crypto]['usd']
                        montant = q * prix
                        
                        self.portefeuille['usd'] += montant
                        self.portefeuille['cryptos'][crypto] -= q
                        
                        if self.portefeuille['cryptos'][crypto] <= 0:
                            del self.portefeuille['cryptos'][crypto]
                        
                        self.sauvegarder_portefeuille()
                        self.mettre_a_jour_portefeuille()
                        
                        messagebox.showinfo(
                            "Succès",
                            f"Vente de {q:.6f} {NOMS.get(crypto)} effectuée !\nMontant reçu: ${montant:,.2f}"
                        )
                        fenetre.destroy()
                        break
            except:
                messagebox.showerror("Erreur", "Quantité invalide")
        
        tk.Button(
            fenetre,
            text="✅ CONFIRMER VENTE",
            bg=COULEURS["red"],
            fg="white",
            font=self.font_gros,
            command=effectuer_vente
        ).pack(pady=20)
    
    def charger_portefeuille(self):
        """Charge le portefeuille depuis le fichier"""
        try:
            with open("wallet_v2.json", "r") as f:
                return json.load(f)
        except:
            return {"usd": 1000, "cryptos": {"bitcoin": 0.001, "dogecoin": 100, "ethereum": 0.01}}
    
    def sauvegarder_portefeuille(self):
        """Sauvegarde le portefeuille"""
        with open("wallet_v2.json", "w") as f:
            json.dump(self.portefeuille, f, indent=4)

# ==================================================
# LANCEMENT
# ==================================================

if __name__ == "__main__":
    root = tk.Tk()
    app = HermesUltraGUI(root)
    root.mainloop()
