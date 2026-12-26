/* Lab 2-2 */
#define _CRT_SECURE_NO_WARNINGS
#include<stdio.h>
#define MAXLINE 80
int main() {
	int a[MAXLINE][MAXLINE], b[MAXLINE][MAXLINE];
	int line, column;
	printf("Input line:\n");
	if (scanf("%d", &line) != 1 || line < 1 || line > MAXLINE) return 1;
	printf("Input column:\n");
	if (scanf("%d", &column) != 1 || column < 1 || column > MAXLINE) return 1;
	printf("Enter a %d*%d matrix:\n",line,column);
	for (int i = 0; i < line; i++) {
		for (int j = 0; j < column; j++) {
			if (scanf("%d", &a[i][j]) != 1) return 1;
		}
	}
	for (int i = 0; i < line; i++) {
		for (int j = 0; j < column; j++) {
			b[j][i] = a[i][j];
		}
	}
	printf("Transposed matrix:\n");
	for (int i = 0; i < column; i++) {
		for (int j = 0; j < line; j++) {
			printf("%d ", b[i][j]);
		}
		printf("\n");
	}
	return 0;
}
