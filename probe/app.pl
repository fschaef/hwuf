use strict; use warnings; use FindBin; use lib "$FindBin::Bin"; use Hwut::Runner;
sub a { print "line 1\n"; sleep 2; print "line 2\n"; }
Hwut::Runner->new(argv => \@ARGV, title => "probe;", choice_map => { a => \&a })->run;
