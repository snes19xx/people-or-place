|    | Assumption            | Test                            | Statistic                                | Sig.   | Reject H0 at .05   |
|---:|:----------------------|:--------------------------------|:-----------------------------------------|:-------|:-------------------|
|  0 | Model significance    | F test                          | F(8, 525) = 226.50                       | <.001  | True               |
|  1 | Normal residuals      | Kolmogorov-Smirnov (Lilliefors) | D = 0.050                                | .005   | True               |
|  2 | Normal residuals      | Shapiro-Wilk                    | W = 0.991                                | .004   | True               |
|  3 | No multicollinearity  | Tolerance, VIF, condition index | min tol. 0.25; max VIF 4.08; max CI 65.6 |        |                    |
|  4 | No heteroskedasticity | Breusch-Pagan (1 df)            | chi2 = 12.37                             | <.001  | True               |
|  5 | No heteroskedasticity | White (44 df)                   | chi2 = 66.60                             | .015   | True               |
|  6 | No outliers           | Standardized residuals beyond 3 | 2 zones                                  |        |                    |