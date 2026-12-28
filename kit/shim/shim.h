/* Force-included (-include) when building Qt with ftlc 0.4.22.
   Each block works around one identified gap; remove when ftlc or Qt fixes it. */
#ifdef __FTLC__
#ifdef __cplusplus
#  include <version>
   /* ftlc's library defines no identity macro; Qt's qstdlibdetection.h needs one. */
#  define _GLIBCXX_RELEASE 15
   /* ftlc bug: a qualified X::strong_ordering / weak_ordering / partial_ordering
      resolves to ftlc's built-in (int-like, 4-byte) std type even when X has its own
      class of that name, as namespace Qt does. PROBING HACK: rename Qt's classes and
      switch off its std interop. Code using std::*_ordering will not compile with this.
      0.4.24 fixes that bug (#46), and Qt compiles without the renames, but linking QtNetwork
      then fails: "cannot convert 'const Qt::strong_ordering' to 'int'" (qhttpheaders.h:36). */
#  include <compare>
#  undef __cpp_lib_three_way_comparison
#  define partial_ordering qtshim_partial_ordering
#  define weak_ordering    qtshim_weak_ordering
#  define strong_ordering  qtshim_strong_ordering
#endif
/* ftlc links all files as one program, so a class must be the same in every file. Qt's modules
   define options that add or remove members; an application normally defines none of them.
   Cancel them, so that Qt is compiled as applications see it. */
#if defined(__cplusplus) && !defined(QT_BOOTSTRAPPED)
#  undef QT_ASCII_CAST_WARNINGS
#  undef QT_EXPLICIT_QFILE_CONSTRUCTION_FROM_PATH
#  undef QT_LEAN_HEADERS
#  undef QT_MOC_COMPAT
#  undef QT_NO_CAST_FROM_ASCII
#  undef QT_NO_CAST_FROM_BYTEARRAY
#  undef QT_NO_CAST_TO_ASCII
#  undef QT_NO_CONTEXTLESS_CONNECT
#  undef QT_NO_DISCONNECT_CONST_CONNECTION
#  undef QT_NO_FOREACH
#  undef QT_NO_JAVA_STYLE_ITERATORS
#  undef QT_NO_NARROWING_CONVERSIONS_IN_CONNECT
#  undef QT_NO_QASCONST
#  undef QT_NO_QEXCHANGE
#  undef QT_NO_QPAIR
#  undef QT_NO_QSNPRINTF
#  undef QT_NO_SCOPED_POINTER
#  undef QT_NO_SINGLE_ARGUMENT_QHASH_OVERLOAD
#  undef QT_NO_STD_FORMAT_SUPPORT
#  undef QT_NO_URL_CAST_FROM_STRING
#  undef QT_NO_USING_NAMESPACE
#  undef QT_TYPESAFE_FLAGS
#  undef QT_USE_NODISCARD_FILE_OPEN
#endif
#if defined(__linux__) && defined(__x86_64__)
#  include <sys/syscall.h>
#  include <sys/wait.h>
#  include <signal.h>
#  ifndef WEXITED
#    define WEXITED 4
#  endif
#  ifndef WNOWAIT
#    define WNOWAIT 0x01000000
#  endif
#  ifndef CLD_EXITED
#    define CLD_EXITED 1
#    define CLD_KILLED 2
#    define CLD_DUMPED 3
#  endif
#  ifndef CLONE_VM
#    define CLONE_VM 0x00000100
#  endif
#  ifndef CLONE_VFORK
#    define CLONE_VFORK 0x00004000
#  endif
#  ifndef __NR_clone
#    define __NR_clone 56
#  endif
#  ifndef __NR_waitid
#    define __NR_waitid 247
#  endif
   /* waitid(), idtype_t and P_* are absent from ftlc's <sys/wait.h>. */
#  ifndef P_ALL
#    define P_ALL 0
#    define P_PID 1
#    define P_PGID 2
#    include <unistd.h>
static inline int waitid(int type, int id, siginfo_t *info, int options)
{ return (int)syscall(__NR_waitid, type, id, info, options, (void *)0); }
#  endif
#endif
/* More names missing from ftlc's headers (values from glibc / Linux x86-64). */
#if defined(__linux__) && defined(__x86_64__)
#  include <unistd.h>
#  include <limits.h>
#  include <stdint.h>
#  include <elf.h>
#  include <sys/ioctl.h>
#  include <sys/statfs.h>
#  include <sys/syscall.h>
#  define statfs64 statfs
#  define fstatfs64 fstatfs
#  ifndef _SC_SYMLOOP_MAX
#    define _SC_SYMLOOP_MAX 173
#  endif
#  ifndef _POSIX_PIPE_BUF
#    define _POSIX_PIPE_BUF 512
#  endif
#  ifndef __NR_futex
#    define __NR_futex 202
#  endif
#  ifndef _IOW
#    define _IOC(d, t, n, s) (((unsigned)(d) << 30) | ((unsigned)(s) << 16) | ((unsigned)(t) << 8) | (unsigned)(n))
#    define _IO(t, n) _IOC(0, t, n, 0)
#    define _IOW(t, n, T) _IOC(1, t, n, sizeof(T))
#    define _IOR(t, n, T) _IOC(2, t, n, sizeof(T))
#    define _IOWR(t, n, T) _IOC(3, t, n, sizeof(T))
#  endif
static inline int renameat(int od, const char *o, int nd, const char *n)
{ return (int)syscall(264, od, o, nd, n); }
static inline ssize_t sendfile(int out, int in, off_t *off, size_t n)
{ return syscall(40, out, in, off, n); }
static inline int mkdirat(int d, const char *p, mode_t m)
{ return (int)syscall(258, d, p, m); }
#include <semaphore.h>
#ifndef SEM_FAILED
#  define SEM_FAILED ((sem_t *)0)
#endif
#define ELFCLASS32 1
#define ELFCLASS64 2
#define ELFCLASSNONE 0
#define ELFDATA2LSB 1
#define ELFDATA2MSB 2
#define ELFDATANONE 0
#define ELFMAG "\177ELF"
#define ELFOSABI_AIX 7
#define ELFOSABI_FREEBSD 9
#define ELFOSABI_HPUX 1
#define ELFOSABI_IRIX 8
#define ELFOSABI_LINUX ELFOSABI_GNU
#define ELFOSABI_NETBSD 2
#define ELFOSABI_OPENBSD 12
#define ELFOSABI_SOLARIS 6
#define ELFOSABI_SYSV 0
#define EM_386 3
#define EM_68K 4
#define EM_AARCH64 183
#define EM_ALPHA 0x9026
#define EM_ARM 40
#define EM_BLACKFIN 106
#define EM_IA_64 50
#define EM_LOONGARCH 258
#define EM_MIPS 8
#define EM_NONE 0
#define EM_PARISC 15
#define EM_PPC 20
#define EM_PPC64 21
#define EM_RISCV 243
#define EM_S390 22
#define EM_SH 42
#define EM_SPARC 2
#define EM_SPARCV9 43
#define EM_X86_64 62
#define ET_CORE 4
#define ET_DYN 3
#define ET_EXEC 2
#define ET_NONE 0
#define ET_REL 1
#define EV_CURRENT 1
#define PF_R (1 << 2)
#define PF_W (1 << 1)
#define PF_X (1 << 0)
#define PT_DYNAMIC 2
#define PT_GNU_EH_FRAME 0x6474e550
#define PT_GNU_PROPERTY 0x6474e553
#define PT_GNU_RELRO 0x6474e552
#define PT_GNU_STACK 0x6474e551
#define PT_INTERP 3
#define PT_LOAD 1
#define PT_NOTE 4
#define PT_NULL 0
#define PT_PHDR 6
#define PT_TLS 7
#define SHF_ALLOC (1 << 1)
#define SHF_EXECINSTR (1 << 2)
#define SHF_STRINGS (1 << 5)
#define SHF_TLS (1 << 10)
#define SHF_WRITE (1 << 0)
#define SHT_DYNAMIC 6
#define SHT_DYNSYM 11
#define SHT_FINI_ARRAY 15
#define SHT_HASH 5
#define SHT_INIT_ARRAY 14
#define SHT_NOBITS 8
#define SHT_NOTE 7
#define SHT_NULL 0
#define SHT_PROGBITS 1
#define SHT_RELA 4
#define SHT_STRTAB 3
#define SHT_SYMTAB 2
typedef uint16_t Elf32_Half; typedef uint32_t Elf32_Word, Elf32_Addr, Elf32_Off;
typedef struct { unsigned char e_ident[16]; Elf32_Half e_type, e_machine; Elf32_Word e_version; Elf32_Addr e_entry;
  Elf32_Off e_phoff, e_shoff; Elf32_Word e_flags; Elf32_Half e_ehsize, e_phentsize, e_phnum, e_shentsize, e_shnum, e_shstrndx; } Elf32_Ehdr;
typedef struct { Elf32_Word sh_name, sh_type, sh_flags; Elf32_Addr sh_addr; Elf32_Off sh_offset;
  Elf32_Word sh_size, sh_link, sh_info, sh_addralign, sh_entsize; } Elf32_Shdr;
typedef struct { Elf32_Word p_type; Elf32_Off p_offset; Elf32_Addr p_vaddr, p_paddr; Elf32_Word p_filesz, p_memsz, p_flags, p_align; } Elf32_Phdr;
typedef struct { Elf32_Word n_namesz, n_descsz, n_type; } Elf32_Nhdr;
#endif
/* ftlc accepts -D_LARGEFILE64_SOURCE but has no *64 names; off_t is already 64-bit here. */
#if defined(__linux__) && defined(__x86_64__)
#  include <sys/types.h>
#  include <sys/stat.h>
#  include <sys/mman.h>
#  include <fcntl.h>
#  include <unistd.h>
#  include <dirent.h>
#  include <stdio.h>
#  define open64 open
#  define lseek64 lseek
#  define mmap64 mmap
#  define ftruncate64 ftruncate
#  define truncate64 truncate
#  define stat64 stat
#  define fstat64 fstat
#  define lstat64 lstat
#  define readdir64 readdir
#  define dirent64 dirent
#  define fopen64 fopen
#  define fseeko64 fseeko
#  define ftello64 ftello
#  define off64_t off_t
#endif
#endif
/* ftlc bug: when files are linked together, a later file can lose the class defined in
   qstringconverter_base.h, depending on how earlier files reached that header.
   Starting every file with it avoids that. The #include must not be inside an #if
   itself (that triggers the bug), hence the macro. */
#if defined(__cplusplus) && !defined(QT_BOOTSTRAPPED) && (defined(QT_BUILD_CORE_LIB) || defined(QT_CORE_LIB))
#  define QTSHIM_FIRST_HEADER <QtCore/qstringconverter_base.h>
#else
#  define QTSHIM_FIRST_HEADER <stddef.h>
#endif
#ifndef PIPE_BUF
#  define PIPE_BUF 4096
#endif
#if defined(QT_BUILD_NETWORK_LIB)
#  include "shim_net.h"
#endif
/* zlib.h: every file must see the same struct z_stream_s */
#ifndef ZLIB_CONST
#  define ZLIB_CONST
#endif
#include QTSHIM_FIRST_HEADER
