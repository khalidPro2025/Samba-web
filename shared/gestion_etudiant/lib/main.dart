import 'package:flutter/material.dart';
import 'screens/inscription_screen.dart';
import 'screens/connexion_screen.dart';

void main() {
  runApp(MyApp());
}

class MyApp extends StatelessWidget {
  @override
  Widget build(BuildContext context) {
    return MaterialApp(
      title: 'Gestion Étudiant',
      theme: ThemeData(primarySwatch: Colors.blue),
      initialRoute: '/inscription',
      routes: {
        '/inscription': (_) => InscriptionScreen(),
        '/connexion': (_) => ConnexionScreen(),
      },
    );
  }
}
