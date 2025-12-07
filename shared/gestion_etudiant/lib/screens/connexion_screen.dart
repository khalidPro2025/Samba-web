import 'package:flutter/material.dart';
import '../database/db_helper.dart';
import '../models/etudiant.dart';

class ConnexionScreen extends StatefulWidget {
  @override
  _ConnexionScreenState createState() => _ConnexionScreenState();
}

class _ConnexionScreenState extends State<ConnexionScreen> {
  final _formKey = GlobalKey<FormState>();
  final TextEditingController _emailController = TextEditingController();
  final TextEditingController _mdpController = TextEditingController();

  void _seConnecter() async {
    if (_formKey.currentState!.validate()) {
      Etudiant? etudiant = await DBHelper()
          .getEtudiant(_emailController.text, _mdpController.text);
      if (etudiant != null) {
        ScaffoldMessenger.of(context).showSnackBar(
          SnackBar(content: Text('Bienvenue, ${etudiant.nom} !')),
        );
      } else {
        ScaffoldMessenger.of(context).showSnackBar(
          SnackBar(content: Text('Email ou mot de passe incorrect')),
        );
      }
    }
  }

  @override
  Widget build(BuildContext context) {
    return Scaffold(
      appBar: AppBar(title: Text('Connexion')),
      body: Padding(
        padding: const EdgeInsets.all(16.0),
        child: Form(
          key: _formKey,
          child: Column(
            children: [
              TextFormField(
                controller: _emailController,
                decoration: InputDecoration(labelText: 'Email'),
                validator: (value) => value!.isEmpty ? 'Entrez votre email' : null,
              ),
              TextFormField(
                controller: _mdpController,
                decoration: InputDecoration(labelText: 'Mot de passe'),
                obscureText: true,
                validator: (value) => value!.isEmpty ? 'Entrez votre mot de passe' : null,
              ),
              SizedBox(height: 20),
              ElevatedButton(
                onPressed: _seConnecter,
                child: Text('Se connecter'),
              ),
            ],
          ),
        ),
      ),
    );
  }
}
