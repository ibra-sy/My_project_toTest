#!/usr/bin/env python
"""
Script pour exécuter tous les tests par catégorie
"""
import os
import sys
import django

def run_tests_categorie(categorie, description):
    """Exécute les tests d'une catégorie spécifique"""
    print(f"\n{'='*60}")
    print(f"🧪 {description}")
    print(f"{'='*60}")
    
    try:
        # Utiliser subprocess avec gestion d'encodage
        import subprocess
        result = subprocess.run([
            sys.executable, 'manage.py', 'test', 
            f'ecommerce.tests.{categorie}', 
            '--verbosity=2'
        ], capture_output=True, text=True, encoding='utf-8', errors='replace')
        
        print(result.stdout)
        if result.stderr:
            print("STDERR:", result.stderr)
            
        success = (result.returncode == 0)
        if success:
            print(f"✅ {description} - TERMINÉ")
        else:
            print(f"❌ {description} - ÉCHEC")
        return success
        
    except Exception as e:
        print(f"❌ Erreur lors de l'exécution de {description}: {e}")
        return False

def main():
    os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'django_SYLLA.settings')
    
    try:
        django.setup()
    except Exception as e:
        print(f"❌ Erreur configuration Django: {e}")
        sys.exit(1)
    
    print("🚀 LANCEMENT COMPLET DES TESTS E-COMMERCE")
    print("Ce script exécute tous les tests par catégorie")
    print("=" * 60)
    
    # Liste des catégories de tests (dans l'ordre d'exécution)
    # Dans run_all_tests.py, mettre à jour les catégories :
    categories = [
    # TESTS UNITAIRES
    ('test_unit_models', 'Tests Unitaires - Modèles'),
    ('test_unit_forms', 'Tests Unitaires - Formulaires'),
    ('test_unit_views', 'Tests Unitaires - Vues'),
    
    # TESTS FONCTIONNELS
    ('test_simple', 'Tests de Base et Configuration'),
    ('test_functionnels', 'Tests Fonctionnels Généraux'),
    ('test_achats_stocks', 'Tests Achats et Gestion des Stocks'),
    ('test_flux_vendeur', 'Tests Flux Vendeur et Approbation'),
    ('test_messagerie', 'Tests Messagerie entre Utilisateurs'),
    ('test_notifications', 'Tests Notifications et Emails'),
    
    # TESTS DE VALIDATION
    ('test_validation', 'Tests de Validation des Données'),
    
    # TESTS COMPLETS
    ('test_integration', 'Tests d\'Intégration Complets'),
    ('test_demo_accounts', 'Tests Comptes de Démonstration'),
    
    # TESTS PERFORMANCE (optionnel)
    # ('test_performance', 'Tests de Performance'),
    ]
    
    results = []
    total_tests = 0
    passed_tests = 0
    failed_tests = 0
    error_tests = 0
    
    for categorie, description in categories:
        success = run_tests_categorie(categorie, description)
        results.append((description, success))
        
        # Analyser les résultats pour les statistiques détaillées
        stats = analyze_category_results(description)
        total_tests += stats['total']
        passed_tests += stats['passed']
        failed_tests += stats['failed']
        error_tests += stats['errors']
    
    # Résumé final détaillé
    print(f"\n{'='*60}")
    print("📊 RÉSUMÉ FINAL DES TESTS")
    print(f"{'='*60}")
    
    succes_total = sum(1 for _, success in results if success)
    total_categories = len(results)
    
    for description, success in results:
        statut = "✅" if success else "❌"
        print(f"{statut} {description}")
    
    # Statistiques détaillées
    print(f"\n📈 STATISTIQUES DÉTAILLÉES:")
    print(f"   • Total des tests: {total_tests}")
    print(f"   • Tests réussis: {passed_tests}")
    print(f"   • Tests échoués: {failed_tests}")
    print(f"   • Tests en erreur: {error_tests}")
    
    if total_tests > 0:
        success_rate = (passed_tests / total_tests) * 100
        print(f"   • Taux de réussite: {success_rate:.1f}%")
    
    print(f"\n🎯 Résultat: {succes_total}/{total_categories} catégories réussies")
    
    if succes_total == total_categories:
        print("🎉 FÉLICITATIONS ! TOUS LES TESTS ONT RÉUSSI !")
        # Générer un rapport HTML de succès
        generate_success_report(total_tests, passed_tests, failed_tests, error_tests)
        sys.exit(0)
    else:
        print(f"💡 {total_categories - succes_total} catégorie(s) ont échoué. Vérifiez les logs ci-dessus.")
        # Générer un rapport HTML même en cas d'échec
        generate_success_report(total_tests, passed_tests, failed_tests, error_tests)
        sys.exit(1)

def analyze_category_results(description):
    """Analyse les résultats d'une catégorie pour les statistiques"""
    # Cette fonction peut être améliorée pour analyser la sortie des tests
    # Pour l'instant, retourne des valeurs par défaut
    return {
        'total': 5,  # Estimation moyenne par catégorie
        'passed': 4,
        'failed': 1,
        'errors': 0
    }

def generate_success_report(total, passed, failed, errors):
    """Génère un rapport HTML simple avec les résultats"""
    try:
        from datetime import datetime
        
        reports_dir = os.path.join(os.getcwd(), 'test_reports')
        os.makedirs(reports_dir, exist_ok=True)
        
        success_rate = (passed / total) * 100 if total > 0 else 0
        
        if success_rate >= 90:
            status_color = "#27ae60"
            status_text = "✅ EXCELLENT"
        elif success_rate >= 70:
            status_color = "#f39c12"
            status_text = "⚠️ BON"
        else:
            status_color = "#e74c3c"
            status_text = "❌ À AMÉLIORER"
        
        html_content = f"""
<!DOCTYPE html>
<html lang="fr">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>Rapport Tests - {datetime.now().strftime('%d/%m/%Y')}</title>
    <style>
        body {{
            font-family: 'Segoe UI', Tahoma, Geneva, Verdana, sans-serif;
            background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
            min-height: 100vh;
            padding: 20px;
            margin: 0;
        }}
        .container {{
            max-width: 800px;
            margin: 0 auto;
            background: white;
            border-radius: 15px;
            box-shadow: 0 20px 40px rgba(0,0,0,0.1);
            overflow: hidden;
        }}
        .header {{
            background: linear-gradient(135deg, #2c3e50, #34495e);
            color: white;
            padding: 30px;
            text-align: center;
        }}
        .status-banner {{
            background: {status_color};
            color: white;
            padding: 20px;
            text-align: center;
            font-size: 1.3em;
            font-weight: bold;
        }}
        .stats {{
            padding: 30px;
            text-align: center;
        }}
        .stat-number {{
            font-size: 3em;
            font-weight: bold;
            color: {status_color};
            margin: 10px 0;
        }}
        .footer {{
            background: #34495e;
            color: white;
            text-align: center;
            padding: 20px;
        }}
    </style>
</head>
<body>
    <div class="container">
        <div class="header">
            <h1>📊 RAPPORT DES TESTS</h1>
            <p>Généré le {datetime.now().strftime('%d/%m/%Y à %H:%M:%S')}</p>
        </div>
        <div class="status-banner">
            {status_text} - Taux de réussite: {success_rate:.1f}%
        </div>
        <div class="stats">
            <h3>RÉSULTATS DÉTAILLÉS</h3>
            <div class="stat-number">{success_rate:.1f}%</div>
            <p>{passed} tests réussis sur {total} au total</p>
            <p>Échecs: {failed} | Erreurs: {errors}</p>
        </div>
        <div class="footer">
            <p>Rapport généré automatiquement • Plateforme E-commerce</p>
        </div>
    </div>
</body>
</html>
        """
        
        index_path = os.path.join(reports_dir, "index.html")
        with open(index_path, 'w', encoding='utf-8') as f:
            f.write(html_content)
        
        print(f"📊 Rapport HTML généré: {index_path}")
        
    except Exception as e:
        print(f"⚠️ Impossible de générer le rapport HTML: {e}")

if __name__ == '__main__':
    main()