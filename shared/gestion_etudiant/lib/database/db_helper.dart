import 'package:path/path.dart';
import 'package:sqflite/sqflite.dart';
import '../models/etudiant.dart';

class DBHelper {
  static final DBHelper _instance = DBHelper._internal();
  factory DBHelper() => _instance;
  DBHelper._internal();

  static Database? _db;

  Future<Database> get database async {
    if (_db != null) return _db!;
    _db = await _initDB();
    return _db!;
  }

  Future<Database> _initDB() async {
    String path = join(await getDatabasesPath(), 'etudiant.db');
    return await openDatabase(
      path,
      version: 1,
      onCreate: (db, version) async {
        await db.execute('''
          CREATE TABLE etudiants(
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            nom TEXT,
            email TEXT,
            motDePasse TEXT
          )
        ''');
      },
    );
  }

  Future<int> insertEtudiant(Etudiant etudiant) async {
    final db = await database;
    return await db.insert('etudiants', etudiant.toMap());
  }

  Future<Etudiant?> getEtudiant(String email, String motDePasse) async {
    final db = await database;
    final res = await db.query(
      'etudiants',
      where: 'email = ? AND motDePasse = ?',
      whereArgs: [email, motDePasse],
    );
    if (res.isNotEmpty) {
      return Etudiant.fromMap(res.first);
    }
    return null;
  }
}
