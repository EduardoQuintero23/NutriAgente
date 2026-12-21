"""Registra 20 casos de prueba funcional REALMENTE ejecutados manualmente.
No dice que fueron aprobados hasta que una persona lo confirme.
Puede cancelarse con Ctrl+C, sin generar datos falsos.
"""
from pathlib import Path
from datetime import datetime

ROOT=Path(__file__).resolve().parent
TARGET=ROOT/'evidencias'/'resultado_pruebas.txt'
# Ajusta o descarta casos si esas funciones no existen en TU version del programa.
CASOS=[
 ('CP-01','Abrir la aplicacion','Aparece una ventana utilizable.'),
 ('CP-02','Iniciar sesion con usuario autorizado','Permite acceso si la funcion existe.'),
 ('CP-03','Intentar iniciar sesion con contrasena incorrecta','Rechaza el acceso si la funcion existe.'),
 ('CP-04','Localizar paciente ficticio 1','Localiza el registro correcto.'),
 ('CP-05','Localizar paciente ficticio 2','Localiza el registro correcto.'),
 ('CP-06','Localizar paciente ficticio 3','Localiza el registro correcto.'),
 ('CP-07','Buscar un nombre que no existe','No muestra un paciente equivocado.'),
 ('CP-08','Abrir el listado de citas','Muestra agenda o citas existentes.'),
 ('CP-09','Crear una cita para paciente ficticio 1','La cita aparece al guardarse.'),
 ('CP-10','Crear una cita para paciente ficticio 2','La cita aparece al guardarse.'),
 ('CP-11','Crear una cita para paciente ficticio 3','La cita aparece al guardarse.'),
 ('CP-12','Intentar crear dos citas en mismo horario','El sistema rechaza horario duplicado si fue implementado.'),
 ('CP-13','Consultar una cita guardada','Se muestran sus datos.'),
 ('CP-14','Cerrar y volver a abrir agenda','Las citas guardadas permanecen.'),
 ('CP-15','Crear consulta para paciente ficticio 1','La consulta queda asociada al paciente.'),
 ('CP-16','Crear consulta para paciente ficticio 2','La consulta queda asociada al paciente.'),
 ('CP-17','Crear consulta para paciente ficticio 3','La consulta queda asociada al paciente.'),
 ('CP-18','Intentar guardar consulta con campo obligatorio vacio','Se rechaza o informa el dato faltante.'),
 ('CP-19','Abrir una consulta guardada','La informacion coincide con lo registrado.'),
 ('CP-20','Cerrar y reabrir la aplicacion','Las citas y consultas siguen disponibles.'),
]

def choose():
    while True:
        v=input('Resultado [A=aprobada, F=fallida, N=no disponible/no ejecutada]: ').strip().upper()
        if v in ('A','F','N'):return v
        print('Escribe A, F o N. No marques A si no probaste el caso.')

def main():
    print('Registro de 20 PRUEBAS FUNCIONALES MANUALES. Usa solamente datos ficticios.')
    print('No modifica SQLite. Solo crea un informe TXT con lo que tu registres.')
    print('Antes de cada respuesta realiza de verdad la accion en la aplicacion.\n')
    rows=[]
    for num,(code,task,expected) in enumerate(CASOS,1):
        print(f'\n{num}/20 {code}: {task}\nEsperado: {expected}')
        state=choose()
        note=input('Observacion/evidencia (breve; sin nombres reales): ').strip()
        rows.append((code,task,expected,state,note))
    counts={k:sum(r[3]==k for r in rows) for k in ('A','F','N')}
    TARGET.parent.mkdir(parents=True,exist_ok=True)
    lines=['NUTRIAGENTE - REGISTRO DE PRUEBAS MANUALES (NO AUTOMATIZADAS)',
           'Fecha: '+datetime.now().astimezone().isoformat(timespec='seconds'),
           'Equipo: Windows del equipo de trabajo (verificar antes de entregar)',
           'Pacientes: tres registros ficticios.','',
           f'Casos registrados: 20; aprobados: {counts["A"]}; fallidos: {counts["F"]}; no ejecutados/no disponibles: {counts["N"]}',
           'El estado de cada prueba se registro por la persona que ejecuta la prueba.','']
    for code,task,expected,state,note in rows:
        lines += [f'{code} | {task}', f'Esperado: {expected}',
                  f'Resultado: {{"A":"APROBADA","F":"FALLIDA","N":"NO EJECUTADA/NO DISPONIBLE"}}[{state}]' if False else f'Resultado: '+{'A':'APROBADA','F':'FALLIDA','N':'NO EJECUTADA/NO DISPONIBLE'}[state],
                  'Observacion: '+(note or '(sin observacion registrada)'), '']
    TARGET.write_text('\n'.join(lines),encoding='utf-8')
    print('\nSe guardo:',TARGET)
    print(f'RESUMEN: aprobados={counts["A"]}, fallidos={counts["F"]}, no ejecutados={counts["N"]}')

if __name__=='__main__':
    try: main()
    except KeyboardInterrupt: print('\nCancelado. No se creo un reporte incompleto.')
