from batch import *

def commission(root,issue):
    pins()
    theme=(STUDY/'themes.txt').read_text().splitlines()
    require(''.join(x[0] for x in theme)==LETTERS,'incomplete themes')
    for line in theme:
        send(root/line[0],{'assignment.txt':line+'\n','ALERT.md':(BASE/'ALERT.md').read_text(),
              'SPECIAL.md':(STUDY/'SPECIAL.md').read_text(),'alert.py':(BASE/'alert.py').read_text()},issue)
if __name__=='__main__':
    os.umask(0o077)
    commission(Path(sys.argv[1]),True)
