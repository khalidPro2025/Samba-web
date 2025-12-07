import 'package:flutter/material.dart';
import '../models/etudiant.dart';
import '../database/db_helper.dart';

class InscriptionScreen extends StatefulWidget {
  @override
  _InscriptionScreenState createState() => _InscriptionScreenState();
}

class _InscriptionScreenState extends State<InscriptionScreen> {
  final _formKey = GlobalKey<FormState>();
  final TextEditingController _nomController = TextEditingController();
  final TextEditingController _emailController = TextEditingController();
  final TextEditingController _mdpController = TextEditingController();

  void _inscrire() async {
    if (_formKey.currentState!.validate()) {
      Etudiant etudiant = Etudiant(
        nom: _nomController.text,
        email: _emailController.text,
        motDePasse: _mdpController.text,
      );

      // Insertar estudiante en la base de datos
      await DBHelper().insertEtudiant(etudiant);

      // Mostrar mensaje de éxito
      ScaffoldMessenger.of(context).showSnackBar(
        SnackBar(content: Text('Inscription réussie !')),
      );

      // Limpiar los campos
      _nomController.clear();
      _emailController.clear();
      _mdpController.clear();

      // Navegar a la pantalla de conexión
      Navigator.pushReplacementNamed(context, '/connexion');
    }
  }

  @override
  Widget build(BuildContext context) {
    return Scaffold(
      appBar: AppBar(title: Text('Inscription')),
      body: Padding(
        padding: const EdgeInsets.all(16.0),
        child: Form(
          key: _formKey,
          child: Column(
            children: [
              TextFormField(
                controller: _nomController,
                decoration: InputDecoration(labelText: 'Nom'),
                validator: (value) => value!.isEmpty ? 'Entrez votre nom' : null,
              ),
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
                onPressed: _inscrire,
                child: Text('S\'inscrire'),
              ),
            ],
          ),
        ),
      ),
    );
  }
}
